# CalcBREAD Final Project

Full-stack FastAPI and PostgreSQL web application featuring JWT authentication, complete calculation BREAD operations (Browse, Read, Edit, Add, Delete) across six arithmetic types (`add`, `sub`, `multiply`, `divide`, `power`, `modulus`), real-time calculation usage analytics, and user profile and password management.

## Live Links

- **GitHub Repository:** [https://github.com/ramiyamamataj/final-project-calcbread](https://github.com/ramiyamamataj/final-project-calcbread)
- **GitHub Actions CI/CD:** [https://github.com/ramiyamamataj/final-project-calcbread/actions](https://github.com/ramiyamamataj/final-project-calcbread/actions)
- **Docker Hub Repository & Tags:** [https://hub.docker.com/r/ramiyamamataj/final-project-calcbread/tags](https://hub.docker.com/r/ramiyamamataj/final-project-calcbread/tags)

## Features

- **JWT Authentication & Security:** User registration, JSON and OAuth2 token login, bcrypt password hashing, and per-user data isolation.
- **Calculation BREAD:** Create, browse, inspect, edit (including switching operation types), and delete calculations across `add`, `sub`, `multiply`, `divide`, `power`, and `modulus`.
- **Usage Analytics Summary:** Real-time metrics endpoint (`GET /calculations/summary`) displaying total calculations, average operand, average result, and most-used operation.
- **User Profile & Password Management:** Dedicated `/profile` interface and API (`GET /users/me`, `PUT /users/me`, `POST /users/me/password`) verifying the current password before hashing and saving a new 12+ character password.

## Local Setup and Running the Application

1. Start PostgreSQL and the FastAPI container with Docker Compose:

```bash
docker compose up -d --build
