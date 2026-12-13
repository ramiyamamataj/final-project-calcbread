# CalcBREAD Final Project

Full-stack FastAPI and PostgreSQL web application featuring JWT authentication, complete calculation BREAD operations (Browse, Read, Edit, Add, Delete) across six arithmetic types (`add`, `sub`, `multiply`, `divide`, `power`, `modulus`), real-time calculation usage analytics, and user profile and password management.

## Live Links

- **GitHub Repository:** https://github.com/ramiyamamataj/final-project-calcbread
- **GitHub Actions CI/CD:** https://github.com/ramiyamamataj/final-project-calcbread/actions
- **Docker Hub Repository & Tags:** https://hub.docker.com/r/ramiyamamataj/final-project-calcbread/tags

## Features

- **JWT Authentication & Security:** User registration, JSON and OAuth2 token login, bcrypt password hashing, and per-user data isolation.
- **Calculation BREAD:** Create, browse, inspect, edit (including switching operation types), and delete calculations across `add`, `sub`, `multiply`, `divide`, `power`, and `modulus`.
- **Usage Analytics Summary:** Real-time metrics endpoint (`GET /calculations/summary`) displaying total calculations, average operand, average result, and most-used operation.
- **User Profile & Password Management:** Dedicated `/profile` interface and API (`GET /users/me`, `PUT /users/me`, `POST /users/me/password`) verifying the current password before hashing and saving a new 12+ character password.

## Local Setup and Running the Application

1. Start PostgreSQL and the FastAPI container with Docker Compose:

```bash
docker compose up -d --build
```

2. Verify both containers are running and healthy:

```bash
docker compose ps
```

3. Open the application in your browser at `http://localhost:8000` (interactive API docs at `http://localhost:8000/docs`).

## Running Tests Locally

Activate the Python virtual environment and run the full unit, integration, and Playwright end-to-end test suite against PostgreSQL:

```bash
source venv/bin/activate
pytest -v -W ignore --cov=app --cov-report=term-missing
```
