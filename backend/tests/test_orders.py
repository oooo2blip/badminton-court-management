import pytest
from fastapi import status
from datetime import datetime, timedelta
from models import OrderStatus, CourtStatus

class TestOrders:
    class TestGetOrders:
        def test_get_orders_success(self, client, user_token, test_order):
            response = client.get(
                "/api/orders/",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 1

        def test_get_orders_without_token(self, client):
            response = client.get("/api/orders/")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

        def test_get_orders_filter_by_status(self, client, user_token, test_order, test_db):
            test_order.status = OrderStatus.PAID
            test_db.commit()
            
            response = client.get(
                "/api/orders/?status=paid",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert all(order["status"] == "paid" for order in data)

        def test_get_orders_other_user(self, client, test_db, test_user, test_order, test_court, test_slot):
            from auth import get_password_hash
            from models import User, UserRole
            
            user2 = User(
                username="user2",
                password_hash=get_password_hash("password123"),
                email="user2@example.com",
                role=UserRole.USER
            )
            test_db.add(user2)
            test_db.commit()
            
            response = client.post(
                "/api/auth/login",
                data={"username": "user2", "password": "password123"}
            )
            user2_token = response.json()["access_token"]
            
            response = client.get(
                "/api/orders/",
                headers={"Authorization": f"Bearer {user2_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data == []

        def test_get_orders_admin_sees_all(self, client, admin_token, test_order):
            response = client.get(
                "/api/orders/",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert len(data) >= 1

    class TestGetOrder:
        def test_get_order_success(self, client, user_token, test_order):
            response = client.get(
                f"/api/orders/{test_order.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == test_order.id

        def test_get_order_not_found(self, client, user_token):
            response = client.get(
                "/api/orders/9999",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND
            assert "订单不存在" in response.json()["detail"]

        def test_get_order_other_user_forbidden(self, client, test_db, test_user, test_order):
            from auth import get_password_hash
            from models import User, UserRole
            
            user2 = User(
                username="user2",
                password_hash=get_password_hash("password123"),
                email="user2@example.com",
                role=UserRole.USER
            )
            test_db.add(user2)
            test_db.commit()
            
            response = client.post(
                "/api/auth/login",
                data={"username": "user2", "password": "password123"}
            )
            user2_token = response.json()["access_token"]
            
            response = client.get(
                f"/api/orders/{test_order.id}",
                headers={"Authorization": f"Bearer {user2_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_get_order_admin_can_view_any(self, client, admin_token, test_order):
            response = client.get(
                f"/api/orders/{test_order.id}",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK

    class TestCreateOrder:
        def test_create_order_success(self, client, user_token, test_court, test_slot):
            booking_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": test_court.id,
                    "time_slot_id": test_slot.id,
                    "booking_date": booking_date,
                    "notes": "测试预约"
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_201_CREATED
            data = response.json()
            assert data["status"] == "pending"
            assert data["total_price"] == test_slot.price

        def test_create_order_nonexistent_court(self, client, user_token, test_slot):
            booking_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": 9999,
                    "time_slot_id": test_slot.id,
                    "booking_date": booking_date
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "场地不存在" in response.json()["detail"]

        def test_create_order_nonexistent_slot(self, client, user_token, test_court):
            booking_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": test_court.id,
                    "time_slot_id": 9999,
                    "booking_date": booking_date
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "时段不存在" in response.json()["detail"]

        def test_create_order_slot_not_belong_to_court(self, client, test_db, user_token, test_court, test_slot):
            from models import Court, CourtStatus
            
            court2 = Court(
                name="场地2",
                price_per_hour=60.0,
                status=CourtStatus.AVAILABLE
            )
            test_db.add(court2)
            test_db.commit()
            
            booking_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": court2.id,
                    "time_slot_id": test_slot.id,
                    "booking_date": booking_date
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "该时段不属于此场地" in response.json()["detail"]

        def test_create_order_court_unavailable(self, client, test_db, user_token, test_court, test_slot):
            test_court.status = CourtStatus.MAINTENANCE
            test_db.commit()
            
            booking_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": test_court.id,
                    "time_slot_id": test_slot.id,
                    "booking_date": booking_date
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "该场地当前不可用" in response.json()["detail"]

        def test_create_order_slot_inactive(self, client, test_db, user_token, test_court, test_slot):
            test_slot.is_active = 0
            test_db.commit()
            
            booking_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": test_court.id,
                    "time_slot_id": test_slot.id,
                    "booking_date": booking_date
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "该时段已停用" in response.json()["detail"]

        def test_create_order_duplicate_slot(self, client, test_db, user_token, test_order, test_court, test_slot, test_user):
            from models import Order, OrderStatus
            
            booking_date = test_order.booking_date.isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": test_court.id,
                    "time_slot_id": test_slot.id,
                    "booking_date": booking_date
                },
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "该时段已被预约" in response.json()["detail"]

        def test_create_order_without_token(self, client, test_court, test_slot):
            booking_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
            response = client.post(
                "/api/orders/",
                json={
                    "court_id": test_court.id,
                    "time_slot_id": test_slot.id,
                    "booking_date": booking_date
                }
            )
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

    class TestPayOrder:
        def test_pay_order_success(self, client, user_token, test_order):
            response = client.post(
                f"/api/orders/{test_order.id}/pay",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "paid"
            assert data["payment_time"] is not None

        def test_pay_order_not_found(self, client, user_token):
            response = client.post(
                "/api/orders/9999/pay",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_pay_order_other_user_forbidden(self, client, test_db, test_user, test_order):
            from auth import get_password_hash
            from models import User, UserRole
            
            user2 = User(
                username="user2",
                password_hash=get_password_hash("password123"),
                email="user2@example.com",
                role=UserRole.USER
            )
            test_db.add(user2)
            test_db.commit()
            
            response = client.post(
                "/api/auth/login",
                data={"username": "user2", "password": "password123"}
            )
            user2_token = response.json()["access_token"]
            
            response = client.post(
                f"/api/orders/{test_order.id}/pay",
                headers={"Authorization": f"Bearer {user2_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_pay_order_already_paid(self, client, test_db, user_token, test_order):
            test_order.status = OrderStatus.PAID
            test_db.commit()
            
            response = client.post(
                f"/api/orders/{test_order.id}/pay",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "订单状态不允许支付" in response.json()["detail"]

        def test_pay_order_cancelled(self, client, test_db, user_token, test_order):
            test_order.status = OrderStatus.CANCELLED
            test_db.commit()
            
            response = client.post(
                f"/api/orders/{test_order.id}/pay",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST

    class TestCancelOrder:
        def test_cancel_order_success(self, client, user_token, test_order):
            response = client.post(
                f"/api/orders/{test_order.id}/cancel",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "cancelled"
            assert data["cancelled_time"] is not None

        def test_cancel_order_not_found(self, client, user_token):
            response = client.post(
                "/api/orders/9999/cancel",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_cancel_order_other_user_forbidden(self, client, test_db, test_user, test_order):
            from auth import get_password_hash
            from models import User, UserRole
            
            user2 = User(
                username="user2",
                password_hash=get_password_hash("password123"),
                email="user2@example.com",
                role=UserRole.USER
            )
            test_db.add(user2)
            test_db.commit()
            
            response = client.post(
                "/api/auth/login",
                data={"username": "user2", "password": "password123"}
            )
            user2_token = response.json()["access_token"]
            
            response = client.post(
                f"/api/orders/{test_order.id}/cancel",
                headers={"Authorization": f"Bearer {user2_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_cancel_order_admin_can_cancel_any(self, client, admin_token, test_order):
            response = client.post(
                f"/api/orders/{test_order.id}/cancel",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK

        def test_cancel_order_already_cancelled(self, client, test_db, user_token, test_order):
            test_order.status = OrderStatus.CANCELLED
            test_db.commit()
            
            response = client.post(
                f"/api/orders/{test_order.id}/cancel",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "订单状态不允许取消" in response.json()["detail"]

        def test_cancel_order_completed(self, client, test_db, user_token, test_order):
            test_order.status = OrderStatus.COMPLETED
            test_db.commit()
            
            response = client.post(
                f"/api/orders/{test_order.id}/cancel",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
