# IS601 Final Project - Calculations App

## Project Overview

The Calculations App is a full-stack web application developed
using FastAPI, PostgreSQL, SQLAlchemy, HTML, CSS, and JavaScript.

The application allows users to create accounts, securely log in,
perform arithmetic calculations, and manage their calculation
history through an interactive web interface.

The additional feature implemented for this final project is
User Profile Management and Password Change.

## Features

### User Authentication

- User registration
- Secure login using JWT authentication
- Password hashing using bcrypt
- Protected API endpoints
- Logout functionality
- Client-side and server-side validation

### Calculator Functionality

- Addition
- Subtraction
- Multiplication
- Division
- Support for multiple comma-separated numbers
- Calculation history
- Division-by-zero handling
- Invalid input validation

### BREAD Operations

| Operation | Description |
|-----------|-------------|
| Browse | View calculation history |
| Read | Retrieve an existing calculation |
| Edit | Update an existing calculation |
| Add | Create a new calculation |
| Delete | Remove an existing calculation |

Users can only access and modify their own calculations.

### Additional Feature: User Profile Management

- View personal account information
- Update first and last name
- Update username and email address
- Change account password
- Verify current password before changing it
- Validate new password and confirmation
- Redirect users to login after changing their password

## Technologies Used

- Python 3.12
- FastAPI
- PostgreSQL 17
- SQLAlchemy
- Pydantic
- JWT
- bcrypt
- HTML
- CSS
- JavaScript
- Jinja2
- Pytest
- Playwright
- Docker
- Docker Compose
- GitHub Actions
- Docker Hub

## Project Structure

```text
final_project/
├── app/
│   ├── core/
│   ├── models/
│   ├── routes/
│   ├── schemas/
│   ├── services/
│   ├── static/
│   │   ├── css/
│   │   └── js/
│   ├── templates/
│   ├── database.py
│   └── database_init.py
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── e2e/
│   └── conftest.py
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── main.py
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Nero141/Final_Project
cd final_project
```

### 2. Configure Environment Variables

```bash
cp .env.example .env
```

Configure the environment variables in the `.env` file.

```env
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=final_project_db

DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/final_project_db

TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/final_project_test_db

SECRET_KEY=YOUR_GENERATED_SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a secure secret key using:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

The example database credentials are intended for local
development only. Use secure credentials in production.

Never commit the `.env` file to GitHub.

### 3. Run Using Docker Compose

```bash
docker compose up -d --build
```

Verify the containers are running:

```bash
docker compose ps
```

Access the application at:

http://localhost:8000

Stop the application:

```bash
docker compose down
```

## Running Locally Without the Web Container

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the PostgreSQL container:

```bash
docker compose up -d db
```

Initialize the database:

```bash
python -m app.database_init
```

Start FastAPI:

```bash
uvicorn main:app --reload
```

## API Endpoints

### Authentication and Profile

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | /users/register | Register a user |
| POST | /users/login | Authenticate a user |
| GET | /users/me | Retrieve user profile |
| PATCH | /users/me | Update user profile |
| PATCH | /users/me/password | Change password |

### Calculator

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /calculations/ | Browse calculations |
| GET | /calculations/{id} | Read a calculation |
| POST | /calculations/ | Add a calculation |
| PUT | /calculations/{id} | Edit a calculation |
| DELETE | /calculations/{id} | Delete a calculation |

### Application Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Check application status |

## Automated Testing

The application includes unit, integration, and end-to-end
tests to verify functionality, security, database persistence,
and frontend interactions.

### Test Results

| Test Category | Passing Tests |
|---------------|---------------|
| Unit Tests | 28 |
| Integration Tests | 22 |
| Authentication E2E Tests | 7 |
| Calculator E2E Tests | 8 |
| Profile E2E Tests | 7 |
| Total | 72 |

All 72 automated tests passed locally and in GitHub Actions.

### Testing Setup

Install Playwright Chromium:

```bash
python -m playwright install --with-deps chromium
```

Start PostgreSQL:

```bash
docker compose up -d db
```

Create the testing database if it does not already exist:

```bash
docker compose exec db psql -U postgres -d postgres \
  -c "CREATE DATABASE final_project_test_db;"
```

The testing database is separate from the development database
to prevent automated tests from modifying application data.

### Run All Tests

```bash
python -m pytest tests/ -v
```

### Run Unit Tests

```bash
python -m pytest tests/unit/ -v
```

### Run Integration Tests

```bash
python -m pytest tests/integration/ -v
```

### Run End-to-End Tests

```bash
python -m pytest tests/e2e/ -v
```

### Generate Code Coverage

```bash
python -m pytest tests/ \
  --cov=app \
  --cov=main \
  --cov-report=term-missing
```

The project achieved 92% code coverage during development.

## Continuous Integration and Deployment

GitHub Actions automates the testing and Docker publication
process.

The CI/CD workflow performs the following steps:

1. Checks out the GitHub repository.
2. Configures Python and PostgreSQL.
3. Installs project dependencies.
4. Installs Playwright Chromium.
5. Initializes the testing database.
6. Runs unit, integration, and E2E tests.
7. Generates a code coverage report.
8. Builds the Docker image after successful testing.
9. Publishes the Docker image to Docker Hub on pushes to main.

Docker Hub credentials are securely stored using GitHub
repository secrets.

Docker images are tagged using both latest and the Git
commit SHA.

## Docker Hub

Docker Hub Repository:

https://hub.docker.com/r/neroblitz/final_project

Pull the published Docker image:

```bash
docker pull YOUR_DOCKERHUB_USERNAME/final_project:latest
```

The image requires a PostgreSQL database and appropriate
environment variables to run.

## Security

The application implements the following security measures:

- Password hashing with bcrypt
- JWT authentication with token expiration
- Protected API endpoints
- User-specific calculation access
- Pydantic request validation
- Client-side input validation
- Environment variables for sensitive configuration
- Separate development and testing databases
- Non-root Docker application user
- GitHub repository secrets for Docker Hub authentication

## Author

Nigel Webb

IS601 Final Project