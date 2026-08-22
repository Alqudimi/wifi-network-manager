import pytest
from models.user import User
from database import db

def test_user_model_creation(app):
    with app.app_context():
        user = User(username="testuser", email="test@example.com", role="user")
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()
        
        retrieved = User.query.filter_by(username="testuser").first()
        assert retrieved is not None
        assert retrieved.username == "testuser"
        assert retrieved.check_password("password123")
        assert not retrieved.check_password("wrongpassword")
        assert retrieved.role == "user"
        assert not retrieved.is_admin()

def test_login_success(client):
    response = client.post('/api/auth/login', json={
        "username": "admin",
        "password": "admin123"
    })
    assert response.status_code == 200
    data = response.get_json()
    assert "token" in data
    assert data["user"]["username"] == "admin"

def test_login_failure(client):
    response = client.post('/api/auth/login', json={
        "username": "admin",
        "password": "wrongpassword"
    })
    assert response.status_code == 401
    assert "error" in response.get_json()

def test_profile_access(client, admin_headers):
    response = client.get('/api/auth/profile', headers=admin_headers)
    assert response.status_code == 200
    assert response.get_json()["username"] == "admin"

def test_profile_update(client, admin_headers):
    response = client.put('/api/auth/profile', headers=admin_headers, json={
        "email": "newadmin@example.com"
    })
    assert response.status_code == 200
    assert response.get_json()["user"]["email"] == "newadmin@example.com"
