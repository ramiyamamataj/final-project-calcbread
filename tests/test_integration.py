def register_and_login(client, username="alice", email="alice@example.com", password="SecurePassword2026!"):
    reg = client.post(
        "/users/register",
        json={
            "username": username,
            "email": email,
            "full_name": "Alice Smith",
            "password": password,
        },
    )
    assert reg.status_code == 201
    login = client.post("/users/login", json={"username": username, "password": password})
    assert login.status_code == 200
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_bread_lifecycle_summary_and_user_isolation(client):
    alice_headers = register_and_login(client, "alice", "alice@example.com")
    bob_headers = register_and_login(client, "bob", "bob@example.com")

    c1 = client.post("/calculations", json={"type": "add", "inputs": [12, 8]}, headers=alice_headers)
    assert c1.status_code == 201
    calc_id = c1.json()["id"]
    assert c1.json()["result"] == 20.0

    c2 = client.post("/calculations", json={"type": "power", "inputs": [3, 3]}, headers=alice_headers)
    assert c2.status_code == 201
    assert c2.json()["result"] == 27.0

    browse = client.get("/calculations", headers=alice_headers)
    assert browse.status_code == 200
    assert len(browse.json()) == 2

    read_one = client.get(f"/calculations/{calc_id}", headers=alice_headers)
    assert read_one.status_code == 200
    assert read_one.json()["result"] == 20.0

    bob_forbidden = client.get(f"/calculations/{calc_id}", headers=bob_headers)
    assert bob_forbidden.status_code == 404

    edited = client.put(
        f"/calculations/{calc_id}",
        json={"type": "multiply", "inputs": [7, 6]},
        headers=alice_headers,
    )
    assert edited.status_code == 200
    assert edited.json()["type"] == "multiply"
    assert edited.json()["result"] == 42.0

    summary = client.get("/calculations/summary", headers=alice_headers)
    assert summary.status_code == 200
    stats = summary.json()
    assert stats["total_calculations"] == 2
    assert stats["highest_result"] == 42.0

    deleted = client.delete(f"/calculations/{calc_id}", headers=alice_headers)
    assert deleted.status_code == 204


def test_profile_update_and_password_rotation(client):
    headers = register_and_login(client, "ramiya", "ramiya@example.com", "InitialPassword2026!")

    me = client.get("/users/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["username"] == "ramiya"

    updated = client.put(
        "/users/me",
        json={
            "username": "ramiya_updated",
            "email": "ramiya.new@example.com",
            "full_name": "Ramiya Mamataj",
        },
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["username"] == "ramiya_updated"

    bad_pw = client.post(
        "/users/me/password",
        json={
            "current_password": "WrongCurrentPassword!",
            "new_password": "RotatedPassword2026!",
            "confirm_password": "RotatedPassword2026!",
        },
        headers=headers,
    )
    assert bad_pw.status_code == 400

    good_pw = client.post(
        "/users/me/password",
        json={
            "current_password": "InitialPassword2026!",
            "new_password": "RotatedPassword2026!",
            "confirm_password": "RotatedPassword2026!",
        },
        headers=headers,
    )
    assert good_pw.status_code == 200

    old_login = client.post(
        "/users/login",
        json={"username": "ramiya_updated", "password": "InitialPassword2026!"},
    )
    assert old_login.status_code == 401

    new_login = client.post(
        "/users/login",
        json={"username": "ramiya_updated", "password": "RotatedPassword2026!"},
    )
    assert new_login.status_code == 200
