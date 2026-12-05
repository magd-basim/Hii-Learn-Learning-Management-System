# Hii Learn – Learning Management System

> **Project status: Under Active Development**  
> Hii Learn is a work in progress. The backend foundation and core identity/authentication features are currently being developed. The complete Learning Management System is not finished, and features described as planned below are not yet available.

## Overview

Hii Learn is a Learning Management System (LMS) project designed to provide a platform where learners can access courses, follow lessons, submit assignments, track their learning progress, and receive certificates.

The project is being developed incrementally, starting with the backend foundation, database structure, and secure user authentication. The long-term goal is to build a complete LMS with separate capabilities for learners, instructors, and administrators.

## Current Development Status

The current repository contains the backend application. The implemented and developed areas are primarily focused on the application foundation and user identity/authentication.

### Backend foundation

- FastAPI application setup and versioned API routing.
- PostgreSQL database connection using SQLAlchemy.
- Database schema management with Alembic.
- Application configuration through environment variables.
- Centralized business exception handling and logging.
- Unit and integration test structure using Pytest.

### Identity and authentication

The repository currently includes implementation for the following authentication-related areas:

- User registration and login.
- Password hashing and password security.
- Access and refresh token handling.
- User session management.
- Email verification.
- Password reset.
- Google OAuth 2.0 / OpenID Connect login.
- Two-factor authentication (2FA), including OTP and recovery-code support.
- User profile and account-related operations.

> These areas are under ongoing development and testing. Their presence in the codebase should not be interpreted as a claim that the entire application is production-ready.

## Planned LMS Features

The following capabilities describe the intended direction of the project. They are planned development areas and should not be considered completed features:

- Course creation and management.
- Lesson and learning-content management.
- Student enrollment in courses.
- Assignment creation and submission.
- Grading and assessment workflows.
- Learning progress tracking.
- Course completion and certificates.
- Role-based access for students, instructors, and administrators.
- Frontend application and integration with the backend API.

## Technology Stack

### Backend

- **Python**
- **FastAPI**
- **PostgreSQL**
- **SQLAlchemy**
- **Psycopg 3**
- **Alembic**
- **Pydantic**
- **Pydantic Settings**
- **PyJWT**
- **pwdlib / Argon2**
- **PyOTP**
- **Pytest**
- **HTTPX**
- **Uvicorn**

The frontend technology and integration are part of the broader project direction. A frontend application is not currently included in this repository snapshot.

## Project Structure

The current repository is organized around the backend application:

```text
Hii-Learn-Learning-Management-System/
├── app_resource/
│   ├── api/
│   │   ├── v1/
│   │   │   └── endpoints/
│   │   ├── dependencies.py
│   │   ├── exception_handlers.py
│   │   └── router.py
│   ├── core/
│   │   ├── config.py
│   │   ├── exceptions.py
│   │   ├── logging.py
│   │   └── security.py
│   ├── database/
│   ├── migration/
│   │   └── versions/
│   ├── models/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   ├── tests/
│   │   ├── integration/
│   │   └── unit/
│   ├── alembic.ini
│   └── main.py
├── .env.example
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## Getting Started

### Requirements

- Python 3.10 or later.
- PostgreSQL.
- Git.

### 1. Clone the repository

```bash
git clone https://github.com/magd-basim/Hii-Learn-Learning-Management-System.git
cd Hii-Learn-Learning-Management-System
```

### 2. Create and activate a virtual environment

**Windows:**

```powershell
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Update the values for your local PostgreSQL database, application secret keys, email/SMTP settings, and Google OAuth credentials as needed. Do not commit real credentials or secret values to the repository.

### 5. Run the application

From the repository root, run:

```bash
uvicorn app_resource.main:app --reload
```

The API will be available locally at:

- API root: http://127.0.0.1:8000/
- Interactive API documentation: http://127.0.0.1:8000/docs
- OpenAPI schema: http://127.0.0.1:8000/openapi.json

Make sure the database and required environment variables are configured before starting the application.

## Running Tests

Run the test suite from the repository root:

```bash
pytest
```

The test suite is organized into unit and integration tests. Some integration tests require a correctly configured test database and environment variables.

## Development Approach

Hii Learn is being built incrementally. The repository will evolve as additional LMS modules are implemented, tested, and integrated.

The README will be updated as the project progresses so that the documented features and setup instructions reflect the actual state of the codebase.

## Contributing

This project is currently under active development. The structure and APIs may change as implementation continues. Contributions and constructive feedback are welcome, but please check the current project status before relying on any planned feature.

## License

No license has been added to this repository yet. Unless a license is added, the project remains under the default copyright terms of its owner.
