import pytest
import jwt

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_hash_password():
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert hashed != password


def test_verify_correct_password():
    password = "TestPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_verify_incorrect_password():
    hashed = hash_password("TestPassword123!")

    assert verify_password("WrongPassword", hashed) is False


def test_password_hash_uses_random_salt():
    password = "TestPassword123!"

    assert hash_password(password) != hash_password(password)


def test_password_exceeds_bcrypt_limit():
    with pytest.raises(ValueError):
        hash_password("a" * 73)


def test_create_access_token():
    token = create_access_token(1)

    assert isinstance(token, str)


def test_decode_access_token():
    token = create_access_token(1)
    payload = decode_access_token(token)

    assert payload["sub"] == "1"
    assert "exp" in payload
    assert "iat" in payload


def test_invalid_access_token():
    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token("invalid_token")