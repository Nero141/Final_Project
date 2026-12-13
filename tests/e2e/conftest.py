import os
import sys
import time
import subprocess
from uuid import uuid4

import httpx
import pytest

from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.user import User


@pytest.fixture(scope="session")
def live_server(test_engine):

    host = "127.0.0.1"
    port = 8001

    base_url = f"http://{host}:{port}"

    environment = os.environ.copy()

    environment["DATABASE_URL"] = settings.TEST_DATABASE_URL

    # Prevent conflicts with an existing server
    try:
        httpx.get(f"{base_url}/health", timeout=1)
    except httpx.RequestError:
        pass
    else:
        pytest.fail("Port 8001 is already serving HTTP requests")

    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            host,
            "--port",
            str(port)
        ],
        env=environment
    )

    try:

        # Wait for the server to become available
        for _ in range(60):

            if process.poll() is not None:
                pytest.fail("E2E server stopped unexpectedly")

            try:

                response = httpx.get(
                    f"{base_url}/health",
                    timeout=1
                )

                if response.status_code == 200:
                    break

            except httpx.RequestError:
                pass

            time.sleep(0.5)

        else:

            pytest.fail("E2E server failed to start")

        yield base_url

    finally:

        if process.poll() is None:

            process.terminate()

            try:
                process.wait(timeout=10)

            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


@pytest.fixture
def test_user(test_engine):

    unique_id = uuid4().hex[:12]

    user_data = {
        "first_name": "Playwright",
        "last_name": "Tester",
        "username": f"e2e_{unique_id}",
        "email": f"e2e_{unique_id}@example.com",
        "password": "TestPassword123!"
    }

    yield user_data

    # Remove the test account after each test
    with Session(test_engine) as db:

        db.execute(
            delete(User).where(
                User.email == user_data["email"]
            )
        )

        db.commit()


@pytest.fixture
def registered_user(live_server, test_user):

    response = httpx.post(
        f"{live_server}/users/register",
        json=test_user,
        timeout=10
    )

    assert response.status_code == 201

    return test_user


@pytest.fixture
def authenticated_page(
    page,
    live_server,
    registered_user
):

    page.goto(f"{live_server}/login")

    page.locator("#username").fill(
        registered_user["username"]
    )

    page.locator("#password").fill(
        registered_user["password"]
    )

    page.get_by_role(
        "button",
        name="Login",
        exact=True
    ).click()

    page.wait_for_url(f"{live_server}/dashboard")

    return page