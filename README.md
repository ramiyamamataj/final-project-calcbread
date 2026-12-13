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

## Project Reflection

Putting together my IS 601 final project finally made it all come together. I finally understand how the backend API, database, and frontend interact to make up a functional application. Updating the user profile information, passwords, activity monitoring, and additional math capabilities, such as power and modulo, in my Calculation BREAD application made it clear how critical the interactions between these components are. Every time a password is updated or a calculation is run, the frontend form, Pydantic validator, SQLAlchemy model, and PostgreSQL database stay in sync to ensure no conflicts arise.

During the development and deployment process, I encountered a few annoying roadblocks. First, the connection to my local database refused to work because of a driver URI issue. After that, my landing page template stopped working and rendered raw text until I rewrote the HTML cleanly and rebuilt the Docker image. Also, my GitHub Actions build was a real pain at first, as my deployment job failed because of a missing Dockerfile commit and an environment gate blocking Docker Hub credentials. Once I deleted the environment gate, committed the missing container files, and tested my password hashing with bcrypt and token resets, I learned that troubleshooting bugs is not a guessing game.
