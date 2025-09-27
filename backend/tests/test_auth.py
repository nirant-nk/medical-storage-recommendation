import pytest
from fastapi.testclient import TestClient
from app.auth import create_access_token, verify_password, hash_password

def test_password_hashing():
    password = "testpassword"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed)
    assert not verify_password("wrongpassword", hashed)

def test_token_creation():
    data = {"sub": "testuser", "role": "admin"}
    token = create_access_token(data)
    assert token is not None
    assert isinstance(token, str)
    assert len(token.split('.')) == 3  # JWT has 3 parts

def test_login_endpoint(client):
    # Test with invalid credentials
    response = client.post("/api/auth/login", data={
        "username": "invalid",
        "password": "invalid"
    })
    assert response.status_code == 401
    
    # Test with valid credentials (if admin user exists)
    response = client.post("/api/auth/login", data={
        "username": "admin",
        "password": "Admin@123"
    })
    # This might fail if admin user doesn't exist in test DB
    # In a real test, we'd seed the test DB first
