from fastapi.testclient import TestClient


def test_register_duplicate_email_returns_conflict(client: TestClient) -> None:
    payload = {
        "owner_name": "Maria Souza",
        "email": "maria@example.com",
        "password": "secret123",
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert second_response.json()["detail"] == "An account with this email already exists"


def test_login_invalid_password_returns_unauthorized(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "owner_name": "Joao Lima",
            "email": "joao@example.com",
            "password": "secret123",
        },
    )

    response = client.post(
        "/auth/login",
        json={"email": "joao@example.com", "password": "wrong123"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid email or password"


def test_register_input_validation_returns_422(client: TestClient) -> None:
    response = client.post(
        "/auth/register",
        json={
            "owner_name": "A",
            "email": "invalid-email",
            "password": "123",
        },
    )

    assert response.status_code == 422


def test_refresh_token_returns_new_tokens(client: TestClient) -> None:
    client.post(
        "/auth/register",
        json={
            "owner_name": "Carla Dias",
            "email": "carla@example.com",
            "password": "secret123",
        },
    )
    login_response = client.post(
        "/auth/login",
        json={"email": "carla@example.com", "password": "secret123"},
    )
    refresh_token = login_response.json()["refresh_token"]

    refresh_response = client.post("/auth/refresh", json={"refresh_token": refresh_token})

    assert refresh_response.status_code == 200
    assert "access_token" in refresh_response.json()
    assert "refresh_token" in refresh_response.json()
