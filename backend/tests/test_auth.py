import pytest
from fastapi import status
from models import UserRole

class TestAuth:
    class TestRegister:
        def test_register_success(self, client, test_db):
            response = client.post(
                "/api/auth/register",
                json={
                    "username": "newuser",
                    "password": "password123",
                    "email": "newuser@example.com",
                    "phone": "13900139000"
                }
            )
            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["username"] == "newuser"
            assert data["email"] == "newuser@example.com"
            assert data["role"] == "user"

        def test_register_duplicate_username(self, client, test_user):
            response = client.post(
                "/api/auth/register",
                json={
                    "username": "testuser",
                    "password": "password123",
                    "email": "another@example.com"
                }
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "用户名已存在" in response.json()["detail"]

        def test_register_duplicate_email(self, client, test_user):
            response = client.post(
                "/api/auth/register",
                json={
                    "username": "anotheruser",
                    "password": "password123",
                    "email": "testuser@example.com"
                }
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "邮箱已被注册" in response.json()["detail"]

        def test_register_invalid_email(self, client):
            response = client.post(
                "/api/auth/register",
                json={
                    "username": "testuser2",
                    "password": "password123",
                    "email": "invalid-email"
                }
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        def test_register_password_too_short(self, client):
            response = client.post(
                "/api/auth/register",
                json={
                    "username": "testuser2",
                    "password": "12345",
                    "email": "test@example.com"
                }
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        def test_register_username_too_short(self, client):
            response = client.post(
                "/api/auth/register",
                json={
                    "username": "ab",
                    "password": "password123",
                    "email": "test@example.com"
                }
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    class TestLogin:
        def test_login_success(self, client, test_user):
            response = client.post(
                "/api/auth/login",
                data={"username": "testuser", "password": "testpassword"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "access_token" in data
            assert data["token_type"] == "bearer"
            assert data["user"]["username"] == "testuser"

        def test_login_wrong_password(self, client, test_user):
            response = client.post(
                "/api/auth/login",
                data={"username": "testuser", "password": "wrongpassword"}
            )
            assert response.status_code == status.HTTP_401_UNAUTHORIZED
            assert "用户名或密码错误" in response.json()["detail"]

        def test_login_nonexistent_user(self, client):
            response = client.post(
                "/api/auth/login",
                data={"username": "nonexistent", "password": "password"}
            )
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

        def test_login_missing_username(self, client):
            response = client.post(
                "/api/auth/login",
                data={"password": "testpassword"}
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    class TestGetCurrentUser:
        def test_get_me_success(self, client, user_token, test_user):
            response = client.get(
                "/api/auth/me",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["username"] == "testuser"
            assert data["email"] == "testuser@example.com"

        def test_get_me_without_token(self, client):
            response = client.get("/api/auth/me")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

        def test_get_me_invalid_token(self, client):
            response = client.get(
                "/api/auth/me",
                headers={"Authorization": "Bearer invalid_token"}
            )
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

    class TestCreateAdmin:
        def test_create_admin_success(self, client, test_db):
            response = client.post("/api/auth/create-admin")
            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["username"] == "admin"

        def test_create_admin_duplicate(self, client, test_admin):
            response = client.post("/api/auth/create-admin")
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "管理员已存在" in response.json()["detail"]
