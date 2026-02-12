import pytest
from flask import json

# Helpers


def add_task(client):
    token = get_token(client)
    data = {"title": "newTask"}
    response = client.post(
        "/api/tasks/me",
        data=json.dumps(data),
        content_type="application/json",
        headers={"Authorization": f"Bearer {token}"},
    )
    return response.get_json()["id"]


def get_token(client):
    client.post(
        "/api/auth/register", json={"username": "michael", "password": "mypass12345"}
    )
    response = client.post(
        "/api/auth/login", json={"username": "michael", "password": "mypass12345"}
    )
    # print(response.get_json())
    return response.get_json()["access_token"]


def test_protected_route(client):
    token = get_token(client)
    response = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    # print(response.status_code)
    # print(response.get_json())
    assert response.status_code == 200


# Test User API


def test_delete_user(client):
    token = get_token(client)
    response = client.delete(
        "/api/users/me", headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200


# Test Task API


def test_add_task(client):
    token = get_token(client)
    data = {"title": "newTask"}
    response = client.post(
        "/api/tasks/me",
        data=json.dumps(data),
        content_type="application/json",
        headers={"Authorization": f"Bearer {token}"},
    )
    # print(response.status_code)
    # print(response.get_json())
    assert response.status_code == 201


def test_complete_task(client):
    token = get_token(client)
    new_task_id = add_task(client)
    data = {"task_id": new_task_id}
    response = client.put(
        "/api/tasks/me",
        data=json.dumps(data),
        content_type="application/json",
        headers={"Authorization": f"Bearer {token}"},
    )
    print(response.status_code)
    print(response.get_json())
    assert response.status_code == 200


def test_delete_task(client):
    token = get_token(client)
    new_task_id = add_task(client)
    data = {"task_id": new_task_id}
    response = client.delete(
        "/api/tasks/me",
        data=json.dumps(data),
        content_type="application/json",
        headers={"Authorization": f"Bearer {token}"},
    )
    print(response.status_code)
    print(response.get_json())
    assert response.status_code == 200
