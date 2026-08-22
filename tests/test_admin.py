import pytest
from models.user import User
from database import db

def test_get_users_admin_only(client, admin_headers):
    response = client.get('/api/admin/users', headers=admin_headers)
    assert response.status_code == 200
    assert "users" in response.get_json()

def test_create_user(client, admin_headers):
    response = client.post('/api/admin/users', headers=admin_headers, json={
        "username": "newoperator",
        "email": "op@example.com",
        "password": "password123",
        "role": "operator"
    })
    assert response.status_code == 201
    assert response.get_json()["user"]["username"] == "newoperator"

def test_delete_user(client, admin_headers, app):
    with app.app_context():
        user = User(username="todelete", email="del@example.com", role="user", password_hash="hash")
        db.session.add(user)
        db.session.commit()
        user_id = user.id
        
    response = client.delete(f'/api/admin/users/{user_id}', headers=admin_headers)
    assert response.status_code == 200
    
    with app.app_context():
        assert User.query.get(user_id) is None

def test_admin_stats(client, admin_headers):
    response = client.get('/api/admin/stats', headers=admin_headers)
    assert response.status_code == 200
    data = response.get_json()
    assert data["total_users"] >= 1
    assert "total_vouchers" in data
