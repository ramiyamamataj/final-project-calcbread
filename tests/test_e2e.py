import os
import subprocess
import time
import urllib.request
import pytest
from playwright.sync_api import sync_playwright
from app.database import Base, engine


@pytest.fixture(scope="module")
def live_server():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    env = os.environ.copy()
    proc = subprocess.Popen(
        ["uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8009"],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    for _ in range(30):
        try:
            with urllib.request.urlopen("http://127.0.0.1:8009/health") as resp:
                if resp.status == 200:
                    break
        except Exception:
            time.sleep(0.3)
    yield "http://127.0.0.1:8009"
    proc.terminate()
    proc.wait(timeout=5)


def test_e2e_bread_analytics_and_profile_password_flow(live_server):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        # Negative login check
        page.goto(f"{live_server}/login")
        page.fill("#username", "nonexistent_user")
        page.fill("#password", "WrongPassword2026!")
        page.click("#login-btn")
        page.wait_for_selector("#alert-box:not(.hidden)")
        assert "Invalid" in page.inner_text("#alert-box")

        # Register positive flow
        page.goto(f"{live_server}/register")
        page.fill("#username", "e2e_ramiya")
        page.fill("#full_name", "Ramiya Mamataj")
        page.fill("#email", "e2e_ramiya@example.com")
        page.fill("#password", "InitialPass2026!")
        page.click("#register-btn")
        page.wait_for_url(f"{live_server}/login", timeout=5000)

        # Login positive flow
        page.fill("#username", "e2e_ramiya")
        page.fill("#password", "InitialPass2026!")
        page.click("#login-btn")
        page.wait_for_url(f"{live_server}/dashboard", timeout=5000)

        # Add calculation & verify analytics card updates
        page.select_option("#calc-type", "power")
        page.fill("#calc-inputs", "2, 8")
        page.click("#save-calc-btn")
        page.wait_for_selector("#status-banner:not(.hidden)")
        assert "256" in page.inner_text("#status-banner")
        page.wait_for_function("document.getElementById('stat-total').textContent.trim() === '1'")

        # Navigate to Profile & update profile + password
        page.click("#nav-profile-link")
        page.wait_for_url(f"{live_server}/profile", timeout=5000)
        page.wait_for_function("document.getElementById('profile-username').value === 'e2e_ramiya'")

        page.fill("#profile-fullname", "Ramiya M. Updated")
        page.click("#save-profile-btn")
        page.wait_for_selector("#profile-alert:not(.hidden)")
        assert "Profile updated successfully" in page.inner_text("#profile-alert")

        page.fill("#current-password", "InitialPass2026!")
        page.fill("#new-password", "RotatedPass2026!")
        page.fill("#confirm-password", "RotatedPass2026!")
        page.click("#change-password-btn")
        page.wait_for_url(f"{live_server}/login", timeout=5000)

        # Re-login with rotated password
        page.fill("#username", "e2e_ramiya")
        page.fill("#password", "RotatedPass2026!")
        page.click("#login-btn")
        page.wait_for_url(f"{live_server}/dashboard", timeout=5000)
        assert "e2e_ramiya" in page.inner_text("#signed-in-user")

        browser.close()
