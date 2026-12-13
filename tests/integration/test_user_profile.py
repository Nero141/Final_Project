from app.models.user import User
from app.core.security import verify_password


def test_get_profile(client, auth_headers):

    response = client.get(
        "/users/me",
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "testuser@example.com"
    assert "password_hash" not in response.json()


def test_update_profile(client, auth_headers):

    response = client.patch(
        "/users/me",
        json={
            "first_name": "Updated",
            "last_name": "Name",
            "username": "updateduser",
            "email": "updated@example.com"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "Updated"
    assert response.json()["last_name"] == "Name"
    assert response.json()["username"] == "updateduser"
    assert response.json()["email"] == "updated@example.com"


def test_partial_profile_update(client, auth_headers):

    response = client.patch(
        "/users/me",
        json={
            "first_name": "Updated"
        },
        headers=auth_headers
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "Updated"
    assert response.json()["username"] == "testuser"


def test_profile_database_persistence(
    client,
    auth_headers,
    db_session
):

    response = client.patch(
        "/users/me",
        json={
            "first_name": "Updated",
            "email": "updated@example.com"
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    user_id = response.json()["id"]

    db_session.expire_all()

    user = db_session.get(User, user_id)

    assert user is not None
    assert user.first_name == "Updated"
    assert user.email == "updated@example.com"


def test_invalid_profile_email(client, auth_headers):

    response = client.patch(
        "/users/me",
        json={
            "email": "invalid-email"
        },
        headers=auth_headers
    )

    assert response.status_code == 422


def test_duplicate_profile_information(client, auth_headers):

    response = client.post(
        "/users/register",
        json={
            "first_name": "Second",
            "last_name": "User",
            "username": "seconduser",
            "email": "seconduser@example.com",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 201

    response = client.patch(
        "/users/me",
        json={
            "username": "seconduser"
        },
        headers=auth_headers
    )

    assert response.status_code == 409

    response = client.patch(
        "/users/me",
        json={
            "email": "seconduser@example.com"
        },
        headers=auth_headers
    )

    assert response.status_code == 409


def test_change_password(client, auth_headers):

    response = client.patch(
        "/users/me/password",
        json={
            "current_password": "TestPassword123!",
            "new_password": "NewPassword123!",
            "confirm_password": "NewPassword123!"
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    assert response.json()["message"] == (
        "Password changed successfully"
    )


def test_incorrect_current_password(client, auth_headers):

    response = client.patch(
        "/users/me/password",
        json={
            "current_password": "IncorrectPassword!",
            "new_password": "NewPassword123!",
            "confirm_password": "NewPassword123!"
        },
        headers=auth_headers
    )

    assert response.status_code == 400


def test_password_mismatch(client, auth_headers):

    response = client.patch(
        "/users/me/password",
        json={
            "current_password": "TestPassword123!",
            "new_password": "NewPassword123!",
            "confirm_password": "DifferentPassword123!"
        },
        headers=auth_headers
    )

    assert response.status_code == 422


def test_login_after_password_change(client, auth_headers):

    response = client.patch(
        "/users/me/password",
        json={
            "current_password": "TestPassword123!",
            "new_password": "NewPassword123!",
            "confirm_password": "NewPassword123!"
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    # Old password should no longer work

    response = client.post(
        "/users/login",
        data={
            "username": "testuser",
            "password": "TestPassword123!"
        }
    )

    assert response.status_code == 401

    # New password should work

    response = client.post(
        "/users/login",
        data={
            "username": "testuser",
            "password": "NewPassword123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()


def test_updated_password_is_hashed(
    client,
    auth_headers,
    db_session
):

    response = client.get(
        "/users/me",
        headers=auth_headers
    )

    assert response.status_code == 200

    user_id = response.json()["id"]

    user = db_session.get(User, user_id)

    old_hash = user.password_hash

    response = client.patch(
        "/users/me/password",
        json={
            "current_password": "TestPassword123!",
            "new_password": "NewPassword123!",
            "confirm_password": "NewPassword123!"
        },
        headers=auth_headers
    )

    assert response.status_code == 200

    db_session.expire_all()

    user = db_session.get(User, user_id)

    assert user.password_hash != old_hash
    assert user.password_hash != "NewPassword123!"

    assert verify_password(
        "NewPassword123!",
        user.password_hash
    )

    assert not verify_password(
        "TestPassword123!",
        user.password_hash
    )


def test_unauthorized_profile_access(client):

    response = client.get("/users/me")

    assert response.status_code == 401

    response = client.patch(
        "/users/me",
        json={
            "first_name": "Unauthorized"
        }
    )

    assert response.status_code == 401

    response = client.patch(
        "/users/me/password",
        json={
            "current_password": "TestPassword123!",
            "new_password": "NewPassword123!",
            "confirm_password": "NewPassword123!"
        }
    )

    assert response.status_code == 401