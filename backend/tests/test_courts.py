import pytest
from fastapi import status
from models import CourtStatus

class TestCourts:
    class TestGetCourts:
        def test_get_courts_success(self, client, user_token, test_court):
            response = client.get(
                "/api/courts/",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 1
            assert data[0]["name"] == "场地1"

        def test_get_courts_without_token(self, client):
            response = client.get("/api/courts/")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

        def test_get_courts_filter_by_status(self, client, user_token, test_db, test_court):
            response = client.get(
                "/api/courts/?status=available",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert all(court["status"] == "available" for court in data)

        def test_get_courts_empty(self, client, user_token):
            response = client.get(
                "/api/courts/",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data == []

    class TestGetCourt:
        def test_get_court_success(self, client, user_token, test_court):
            response = client.get(
                f"/api/courts/{test_court.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == test_court.id
            assert data["name"] == "场地1"

        def test_get_court_not_found(self, client, user_token):
            response = client.get(
                "/api/courts/9999",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND
            assert "场地不存在" in response.json()["detail"]

        def test_get_court_without_token(self, client, test_court):
            response = client.get(f"/api/courts/{test_court.id}")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

    class TestCreateCourt:
        def test_create_court_success(self, client, admin_token):
            response = client.post(
                "/api/courts/",
                json={
                    "name": "新场地",
                    "description": "新测试场地",
                    "price_per_hour": 60.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["name"] == "新场地"
            assert data["status"] == "available"

        def test_create_court_duplicate_name(self, client, admin_token, test_court):
            response = client.post(
                "/api/courts/",
                json={
                    "name": "场地1",
                    "description": "重复场地",
                    "price_per_hour": 60.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "场地名称已存在" in response.json()["detail"]

        def test_create_court_non_admin(self, client, user_token):
            response = client.post(
                "/api/courts/",
                json={
                    "name": "新场地",
                    "price_per_hour": 60.0
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_create_court_invalid_price(self, client, admin_token):
            response = client.post(
                "/api/courts/",
                json={
                    "name": "新场地",
                    "price_per_hour": -10.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        def test_create_court_empty_name(self, client, admin_token):
            response = client.post(
                "/api/courts/",
                json={
                    "name": "",
                    "price_per_hour": 60.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    class TestUpdateCourt:
        def test_update_court_success(self, client, admin_token, test_court):
            response = client.put(
                f"/api/courts/{test_court.id}",
                json={
                    "name": "更新后的场地",
                    "price_per_hour": 80.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["name"] == "更新后的场地"
            assert data["price_per_hour"] == 80.0

        def test_update_court_not_found(self, client, admin_token):
            response = client.put(
                "/api/courts/9999",
                json={
                    "name": "更新后的场地"
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_update_court_duplicate_name(self, client, admin_token, test_db, test_court):
            court2 = test_db.query(type(test_court)).filter(type(test_court).name == test_court.name).first()
            test_db.add(type(test_court)(
                name="场地2",
                price_per_hour=50.0,
                status=CourtStatus.AVAILABLE
            ))
            test_db.commit()
            
            response = client.put(
                f"/api/courts/{test_court.id}",
                json={
                    "name": "场地2"
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST

        def test_update_court_non_admin(self, client, user_token, test_court):
            response = client.put(
                f"/api/courts/{test_court.id}",
                json={
                    "name": "更新后的场地"
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

    class TestDeleteCourt:
        def test_delete_court_success(self, client, admin_token, test_court):
            response = client.delete(
                f"/api/courts/{test_court.id}",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_204_NO_CONTENT

        def test_delete_court_not_found(self, client, admin_token):
            response = client.delete(
                "/api/courts/9999",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_delete_court_non_admin(self, client, user_token, test_court):
            response = client.delete(
                f"/api/courts/{test_court.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN
