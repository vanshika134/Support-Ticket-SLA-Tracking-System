
from app.services.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)


def test_password_is_hashed():
    password = "TestPassword123"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password_is_rejected():
    hashed = hash_password("CorrectPassword123")

    assert not verify_password("WrongPassword123", hashed)


def test_access_token_creation_and_decoding():
    data = {"sub": "test123@gmail.com"}

    token = create_access_token(data)
    decoded = decode_access_token(token)

    assert decoded["sub"] == "test123@gmail.com"
    assert "exp" in decoded
