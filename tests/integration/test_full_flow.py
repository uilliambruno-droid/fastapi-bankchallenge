from fastapi.testclient import TestClient


def test_full_transaction_flow(client: TestClient) -> None:
    register_response = client.post(
        "/auth/register",
        json={
            "owner_name": "Maria Souza",
            "email": "maria@example.com",
            "password": "secret123",
        },
    )
    assert register_response.status_code == 201
    assert register_response.json()["balance"] == "0.00"

    login_response = client.post(
        "/auth/login",
        json={"email": "maria@example.com", "password": "secret123"},
    )
    assert login_response.status_code == 200

    payload = login_response.json()
    headers = {"Authorization": f"Bearer {payload['access_token']}"}

    deposit_response = client.post(
        "/transactions",
        json={
            "transaction_type": "deposit",
            "amount": "250.00",
            "description": "Initial deposit",
        },
        headers=headers,
    )
    assert deposit_response.status_code == 201
    assert deposit_response.json()["amount"] == "250.00"

    withdraw_response = client.post(
        "/transactions",
        json={
            "transaction_type": "withdrawal",
            "amount": "90.00",
            "description": "ATM withdrawal",
        },
        headers=headers,
    )
    assert withdraw_response.status_code == 201

    statement_response = client.get("/transactions/statement", headers=headers)
    assert statement_response.status_code == 200
    statement_payload = statement_response.json()
    assert statement_payload["balance"] == "160.00"
    assert len(statement_payload["transactions"]) == 2
    assert statement_response.headers.get("x-frame-options") == "DENY"
    assert "x-request-id" in statement_response.headers
