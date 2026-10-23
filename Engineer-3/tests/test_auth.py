from datetime import timedelta

import jwt
import pytest

from app.core.config import get_settings
from app.core.security import create_access_token, hash_password, verify_password
from app.core.time import utcnow

CREDS = {"email": "new@example.com", "password": "Passw0rd123"}


def test_register_success(client):
    response = client.post("/auth/register", json=CREDS)
    assert response.status_code == 201
    body = response.json()
    assert body["email"] == CREDS["email"]
    assert "password" not in body and "hashed_password" not in body


def test_register_duplicate_email(client):
    client.post("/auth/register", json=CREDS)
    assert client.post("/auth/register", json=CREDS).status_code == 409


def test_register_duplicate_email_is_case_insensitive(client):
    client.post("/auth/register", json=CREDS)
    other = {**CREDS, "email": CREDS["email"].upper()}
    assert client.post("/auth/register", json=other).status_code == 409


@pytest.mark.parametrize("password", ["short1", "onlyletterslong", "123456789"])
def test_register_rejects_weak_password(client, password):
    response = client.post("/auth/register", json={**CREDS, "password": password})
    assert response.status_code == 422


def test_register_rejects_invalid_email(client):
    response = client.post("/auth/register", json={**CREDS, "email": "not-an-email"})
    assert response.status_code == 422


def test_login_success(client):
    client.post("/auth/register", json=CREDS)
    response = client.post(
        "/auth/login", data={"username": CREDS["email"], "password": CREDS["password"]}
    )
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_wrong_password(client):
    client.post("/auth/register", json=CREDS)
    response = client.post(
        "/auth/login", data={"username": CREDS["email"], "password": "Wrong12345"}
    )
    assert response.status_code == 401


def test_login_unknown_user(client):
    response = client.post(
        "/auth/login", data={"username": "ghost@example.com", "password": "Passw0rd123"}
    )
    assert response.status_code == 401


def test_me_with_valid_token(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["email"] == "alice@example.com"


def test_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"


def test_me_with_garbage_token(client):
    response = client.get("/auth/me", headers={"Authorization": "Bearer not.a.token"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid token"


def test_me_with_expired_token(client):
    token = create_access_token(1, expires_delta=timedelta(seconds=-10))
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json()["detail"] == "Token has expired"


def test_me_with_token_signed_by_wrong_secret(client):
    settings = get_settings()
    token = jwt.encode(
        {"sub": "1", "exp": utcnow() + timedelta(minutes=5)},
        "some-other-secret-that-is-long-enough-123",
        algorithm=settings.jwt_algorithm,
    )
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_me_with_token_missing_subject(client):
    settings = get_settings()
    token = jwt.encode(
        {"exp": utcnow() + timedelta(minutes=5)},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401


def test_me_for_user_that_no_longer_exists(client):
    token = create_access_token(9999)
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 401
    assert response.json()["detail"] == "User not found"


def test_password_hashing():
    hashed = hash_password("Passw0rd123")
    assert hashed != "Passw0rd123"
    assert verify_password("Passw0rd123", hashed)
    assert not verify_password("Wrong12345", hashed)
