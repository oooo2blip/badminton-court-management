import pytest
from fastapi import status

class TestSlots:
    class TestGetSlots:
        def test_get_slots_success(self, client, user_token, test_slot):
            response = client.get(
                "/api/slots/",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 1
            assert data[0]["start_time"] == "09:00"

        def test_get_slots_without_token(self, client):
            response = client.get("/api/slots/")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

        def test_get_slots_filter_by_court(self, client, user_token, test_slot, test_court):
            response = client.get(
                f"/api/slots/?court_id={test_court.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert all(slot["court_id"] == test_court.id for slot in data)

        def test_get_slots_filter_by_active(self, client, user_token, test_slot):
            response = client.get(
                "/api/slots/?is_active=1",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert all(slot["is_active"] == 1 for slot in data)

        def test_get_slots_empty(self, client, user_token):
            response = client.get(
                "/api/slots/",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data == []

    class TestGetSlot:
        def test_get_slot_success(self, client, user_token, test_slot):
            response = client.get(
                f"/api/slots/{test_slot.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == test_slot.id
            assert data["start_time"] == "09:00"

        def test_get_slot_not_found(self, client, user_token):
            response = client.get(
                "/api/slots/9999",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND
            assert "时段不存在" in response.json()["detail"]

        def test_get_slot_without_token(self, client, test_slot):
            response = client.get(f"/api/slots/{test_slot.id}")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

    class TestCreateSlot:
        def test_create_slot_success(self, client, admin_token, test_court):
            response = client.post(
                "/api/slots/",
                json={
                    "court_id": test_court.id,
                    "start_time": "10:00",
                    "end_time": "11:00",
                    "price": 50.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["start_time"] == "10:00"
            assert data["is_active"] == 1

        def test_create_slot_nonexistent_court(self, client, admin_token):
            response = client.post(
                "/api/slots/",
                json={
                    "court_id": 9999,
                    "start_time": "10:00",
                    "end_time": "11:00",
                    "price": 50.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "场地不存在" in response.json()["detail"]

        def test_create_slot_duplicate(self, client, admin_token, test_slot):
            response = client.post(
                "/api/slots/",
                json={
                    "court_id": test_slot.court_id,
                    "start_time": "09:00",
                    "end_time": "10:00",
                    "price": 60.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "该时段已存在" in response.json()["detail"]

        def test_create_slot_non_admin(self, client, user_token, test_court):
            response = client.post(
                "/api/slots/",
                json={
                    "court_id": test_court.id,
                    "start_time": "10:00",
                    "end_time": "11:00",
                    "price": 50.0
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_create_slot_invalid_time_format(self, client, admin_token, test_court):
            response = client.post(
                "/api/slots/",
                json={
                    "court_id": test_court.id,
                    "start_time": "9:00",
                    "end_time": "10:00",
                    "price": 50.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

        def test_create_slot_invalid_price(self, client, admin_token, test_court):
            response = client.post(
                "/api/slots/",
                json={
                    "court_id": test_court.id,
                    "start_time": "10:00",
                    "end_time": "11:00",
                    "price": -10.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    class TestUpdateSlot:
        def test_update_slot_success(self, client, admin_token, test_slot):
            response = client.put(
                f"/api/slots/{test_slot.id}",
                json={
                    "start_time": "11:00",
                    "end_time": "12:00",
                    "price": 60.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["start_time"] == "11:00"
            assert data["price"] == 60.0

        def test_update_slot_not_found(self, client, admin_token):
            response = client.put(
                "/api/slots/9999",
                json={
                    "price": 60.0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_update_slot_duplicate_time(self, client, admin_token, test_db, test_slot, test_court):
            test_db.add(type(test_slot)(
                court_id=test_court.id,
                start_time="11:00",
                end_time="12:00",
                price=50.0,
                is_active=1
            ))
            test_db.commit()
            
            response = client.put(
                f"/api/slots/{test_slot.id}",
                json={
                    "start_time": "11:00",
                    "end_time": "12:00"
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST

        def test_update_slot_non_admin(self, client, user_token, test_slot):
            response = client.put(
                f"/api/slots/{test_slot.id}",
                json={
                    "price": 60.0
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_update_slot_deactivate(self, client, admin_token, test_slot):
            response = client.put(
                f"/api/slots/{test_slot.id}",
                json={
                    "is_active": 0
                },
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["is_active"] == 0

    class TestDeleteSlot:
        def test_delete_slot_success(self, client, admin_token, test_slot):
            response = client.delete(
                f"/api/slots/{test_slot.id}",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_204_NO_CONTENT

        def test_delete_slot_not_found(self, client, admin_token):
            response = client.delete(
                "/api/slots/9999",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_delete_slot_non_admin(self, client, user_token, test_slot):
            response = client.delete(
                f"/api/slots/{test_slot.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN
