import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from app.database import Base, engine
from app.models import user as _user_model  # noqa: F401
from app.models import calculation as _calc_model  # noqa: F401
from app.routers import users, calculations

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("calcbread")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Initializing database tables")
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="CalcBREAD Final Project",
    description="Full-stack JWT-secured Calculation BREAD, Usage Analytics, and User Profile API",
    version="2.0.0",
    lifespan=lifespan,
)

templates = Jinja2Templates(directory="templates")

app.include_router(users.router)
app.include_router(calculations.router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/", response_class=HTMLResponse)
def home_page(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html")


@app.get("/profile", response_class=HTMLResponse)
def profile_page(request: Request):
    return templates.TemplateResponse(request=request, name="profile.html")
