from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import get_settings


def create_test_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "traveller@example.com",
            "full_name": "Winter Traveller",
            "password": "WinterSafePassword2026!",
        },
    )

    assert response.status_code == 201
    return response.json()


def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "traveller@example.com",
            "full_name": "Winter Traveller",
            "password": "WinterSafePassword2026!",
        },
    )

    assert response.status_code == 201
    assert response.json()["email"] == "traveller@example.com"
    assert "hashed_password" not in response.json()


def test_duplicate_registration(client):
    create_test_user(client)

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "traveller@example.com",
            "full_name": "Another Traveller",
            "password": "AnotherSafePassword2026!",
        },
    )

    assert response.status_code == 409


def test_successful_login(client):
    create_test_user(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "traveller@example.com",
            "password": "WinterSafePassword2026!",
        },
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_wrong_password(client):
    create_test_user(client)

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "traveller@example.com",
            "password": "IncorrectPassword2026!",
        },
    )

    assert response.status_code == 401


def test_protected_profile_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_protected_profile_with_token(client):
    create_test_user(client)

    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "traveller@example.com",
            "password": "WinterSafePassword2026!",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == "traveller@example.com"


def test_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid.token.value"},
    )

    assert response.status_code == 401


def test_expired_token(client):
    settings = get_settings()

    now = datetime.now(timezone.utc)

    expired_token = jwt.encode(
        {
            "sub": "1",
            "iat": now - timedelta(hours=2),
            "exp": now - timedelta(hours=1),
            "type": "access",
        },
        settings.JWT_SECRET_KEY,
        algorithm="HS256",
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {expired_token}"},
    )

    assert response.status_code == 401