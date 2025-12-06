import pytest
from rest_controller import app 

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

def test_login_invalid_user(client):
    payload = {
        "userIdentifier": "wrong@user.com",
        "password": "admin@123"
    }
    response = client.post('/api/auth/login', json=payload)
    assert response.status_code == 401

    data = response.get_json()
    assert "message" in data
    assert data["message"] == "Invalid user"

def test_login_invalid_password(client):
    payload = {
        "userIdentifier": "admin@insightify.com",
        "password": "wrongpassword"
    }
    response = client.post('/api/auth/login', json=payload)
    assert response.status_code == 401

    data = response.get_json()
    assert "message" in data
    assert data["message"] == "Invalid password"

def test_login_missing_fields(client):
    # Missing password
    payload = {"userIdentifier": "admin@insightify.com"}
    response = client.post('/api/auth/login', json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert "message" in data
    assert data["message"] == "Missing credentials"

    # Missing userIdentifier
    payload = {"password": "admin@123"}
    response = client.post('/api/auth/login', json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert "message" in data
    assert data["message"] == "Missing credentials"

def test_login_success(client):
    payload = {
        "userIdentifier": "admin@insightify.com",
        "password": "admin@123"
    }
    response = client.post('/api/auth/login', json=payload)
    assert response.status_code == 200

    data = response.get_json()
    assert "token" in data
    assert "role" in data
    assert data["role"] == "admin"
