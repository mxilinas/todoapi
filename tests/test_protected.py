import pytest


def get_token(client):
    client.post(
        "/api/auth/register", json={"username": "michael", "password": "mypass12345"}
    )
    response = client.post(
        "/api/auth/login", json={"username": "michael", "password": "mypass12345"}
    )
    print(response.get_json())
    return response.get_json()["access_token"]


def test_protected_route(client):
    token = get_token(client)
    response = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    print(response.status_code)
    print(response.get_json())
    assert response.status_code == 200
