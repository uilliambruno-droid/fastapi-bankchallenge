from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, email: str = "maria@example.com") -> dict[str, str]:
    client.post(
        "/auth/register",
        json={
            "owner_name": "Maria Souza",
            "email": email,
            "password": "secret123",
        },
    )
    login_response = client.post(
        "/auth/login",
        json={"email": email, "password": "secret123"},
    )
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_transaction_requires_authorization(client: TestClient) -> None:
    response = client.post(
        "/transactions",
        json={"transaction_type": "deposit", "amount": "10.00"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"


def test_create_transaction_with_invalid_token_returns_401(client: TestClient) -> None:
    response = client.post(
        "/transactions",
        json={"transaction_type": "deposit", "amount": "10.00"},
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or expired token"


def test_transaction_validation_returns_422(client: TestClient) -> None:
    headers = _auth_headers(client)
    response = client.post(
        "/transactions",
        json={"transaction_type": "deposit", "amount": "0.00"},
        headers=headers,
    )

    assert response.status_code == 422


def test_withdrawal_without_balance_returns_conflict(client: TestClient) -> None:
    headers = _auth_headers(client, email="joao@example.com")

    response = client.post(
        "/transactions",
        json={"transaction_type": "withdrawal", "amount": "10.00"},
        headers=headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == "Insufficient balance for this withdrawal"
