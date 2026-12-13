import pytest
from pydantic import ValidationError

from app.schemas.user import (
    UserProfileUpdate,
    PasswordChange
)


def test_valid_profile_update():

    profile = UserProfileUpdate(
        first_name="John",
        last_name="Smith",
        username="johnsmith",
        email="johnsmith@example.com"
    )

    assert profile.first_name == "John"
    assert profile.last_name == "Smith"
    assert profile.username == "johnsmith"
    assert profile.email == "johnsmith@example.com"


def test_partial_profile_update():

    profile = UserProfileUpdate(
        first_name="John"
    )

    assert profile.model_dump(exclude_unset=True) == {
        "first_name": "John"
    }


def test_invalid_email():

    with pytest.raises(ValidationError):

        UserProfileUpdate(
            email="invalid-email"
        )


def test_short_username():

    with pytest.raises(ValidationError):

        UserProfileUpdate(
            username="ab"
        )


def test_null_profile_field():

    with pytest.raises(ValidationError):

        UserProfileUpdate(
            first_name=None
        )


def test_valid_password_change():

    password = PasswordChange(
        current_password="OldPassword123!",
        new_password="NewPassword123!",
        confirm_password="NewPassword123!"
    )

    assert password.new_password == "NewPassword123!"


def test_short_new_password():

    with pytest.raises(ValidationError):

        PasswordChange(
            current_password="OldPassword123!",
            new_password="short",
            confirm_password="short"
        )


def test_mismatched_passwords():

    with pytest.raises(ValidationError):

        PasswordChange(
            current_password="OldPassword123!",
            new_password="NewPassword123!",
            confirm_password="DifferentPassword123!"
        )


def test_same_password():

    with pytest.raises(ValidationError):

        PasswordChange(
            current_password="OldPassword123!",
            new_password="OldPassword123!",
            confirm_password="OldPassword123!"
        )


def test_password_exceeds_byte_limit():

    with pytest.raises(ValidationError):

        PasswordChange(
            current_password="OldPassword123!",
            new_password="a" * 73,
            confirm_password="a" * 73
        )