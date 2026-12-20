from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
)


def test_password_is_hashed():
    password = "WinterSafePassword2026!"

    hashed = hash_password(password)

    assert hashed != password
    assert verify_password(password, hashed)


def test_wrong_password_is_rejected():
    hashed = hash_password("CorrectPassword2026!")

    assert not verify_password(
        "WrongPassword2026!",
        hashed,
    )


def test_jwt_contains_user_identity():
    token, expires_in = create_access_token(123)

    payload = decode_access_token(token)

    assert payload["sub"] == "123"
    assert payload["type"] == "access"
    assert expires_in == 1800