import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.database import Base, get_db

import app.models

from main import app


# =========================
# Testing Database
# =========================

@pytest.fixture(scope="session")
def test_engine():

    if not settings.TEST_DATABASE_URL:
        raise RuntimeError("TEST_DATABASE_URL is not configured")

    engine = create_engine(settings.TEST_DATABASE_URL)

    if engine.url.database != "final_project_test_db":
        engine.dispose()
        raise RuntimeError("Incorrect testing database")

    Base.metadata.create_all(bind=engine)

    yield engine

    engine.dispose()


# =========================
# Database Session
# =========================

@pytest.fixture
def db_session(test_engine):

    connection = test_engine.connect()
    transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )

    session = TestingSessionLocal()

    try:
        yield session

    finally:
        session.close()

        if transaction.is_active:
            transaction.rollback()

        connection.close()


# =========================
# FastAPI Test Client
# =========================

@pytest.fixture
def client(db_session):

    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:

        with TestClient(app) as test_client:
            yield test_client

    finally:
        app.dependency_overrides.pop(get_db, None)


# =========================
# Authenticated Test User
# =========================

@pytest.fixture
def auth_headers(client):

    user_data = {
        "first_name": "Test",
        "last_name": "User",
        "username": "testuser",
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }

    response = client.post(
        "/users/register",
        json=user_data
    )

    assert response.status_code == 201

    response = client.post(
        "/users/login",
        data={
            "username": user_data["username"],
            "password": user_data["password"]
        }
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }