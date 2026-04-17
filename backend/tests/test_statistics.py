import pytest
from fastapi import status
from datetime import datetime, timedelta
from models import OrderStatus

class TestStatistics:
    class TestOverview:
        def test_get_overview_success(self, client, admin_token, test_db, test_user, test_court, test_slot):
            from models import Order
            
            order1 = Order(
                user_id=test_user.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=datetime.utcnow(),
                status=OrderStatus.PAID,
                total_price=50.0,
                payment_time=datetime.utcnow()
            )
            order2 = Order(
                user_id=test_user.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=datetime.utcnow(),
                status=OrderStatus.PENDING,
                total_price=50.0
            )
            test_db.add_all([order1, order2])
            test_db.commit()
            
            response = client.get(
                "/api/statistics/overview",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert "total_orders" in data
            assert "total_revenue" in data
            assert "pending_orders" in data
            assert "completed_orders" in data
            assert "cancelled_orders" in data
            assert "active_users" in data
            assert data["total_orders"] == 2
            assert data["pending_orders"] == 1
            assert data["total_revenue"] >= 50.0

        def test_get_overview_non_admin_forbidden(self, client, user_token):
            response = client.get(
                "/api/statistics/overview",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_get_overview_without_token(self, client):
            response = client.get("/api/statistics/overview")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

        def test_get_overview_empty(self, client, admin_token):
            response = client.get(
                "/api/statistics/overview",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["total_orders"] == 0
            assert data["total_revenue"] == 0.0
            assert data["pending_orders"] == 0
            assert data["active_users"] == 0

    class TestDaily:
        def test_get_daily_success(self, client, admin_token, test_db, test_user, test_court, test_slot):
            from models import Order
            
            today = datetime.utcnow()
            yesterday = today - timedelta(days=1)
            
            order1 = Order(
                user_id=test_user.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=today,
                status=OrderStatus.PAID,
                total_price=50.0,
                payment_time=today,
                created_at=today
            )
            order2 = Order(
                user_id=test_user.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=yesterday,
                status=OrderStatus.COMPLETED,
                total_price=60.0,
                payment_time=yesterday,
                created_at=yesterday
            )
            test_db.add_all([order1, order2])
            test_db.commit()
            
            response = client.get(
                "/api/statistics/daily?days=7",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 2
            assert "date" in data[0]
            assert "order_count" in data[0]
            assert "revenue" in data[0]

        def test_get_daily_non_admin_forbidden(self, client, user_token):
            response = client.get(
                "/api/statistics/daily",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_get_daily_empty(self, client, admin_token):
            response = client.get(
                "/api/statistics/daily",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data == []

    class TestTopUsers:
        def test_get_top_users_success(self, client, admin_token, test_db, test_user, test_court, test_slot):
            from models import Order
            
            order1 = Order(
                user_id=test_user.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=datetime.utcnow(),
                status=OrderStatus.PAID,
                total_price=50.0,
                payment_time=datetime.utcnow()
            )
            order2 = Order(
                user_id=test_user.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=datetime.utcnow(),
                status=OrderStatus.COMPLETED,
                total_price=60.0,
                payment_time=datetime.utcnow()
            )
            test_db.add_all([order1, order2])
            test_db.commit()
            
            response = client.get(
                "/api/statistics/top-users?limit=10",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 1
            assert "id" in data[0]
            assert "username" in data[0]
            assert "order_count" in data[0]
            assert "total_spent" in data[0]
            assert data[0]["order_count"] == 2
            assert data[0]["total_spent"] == 110.0

        def test_get_top_users_non_admin_forbidden(self, client, user_token):
            response = client.get(
                "/api/statistics/top-users",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_get_top_users_empty(self, client, admin_token):
            response = client.get(
                "/api/statistics/top-users",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data == []

        def test_get_top_users_with_limit(self, client, admin_token, test_db, test_user, test_court, test_slot):
            from auth import get_password_hash
            from models import User, UserRole, Order
            
            user2 = User(
                username="user2",
                password_hash=get_password_hash("password123"),
                email="user2@example.com",
                role=UserRole.USER
            )
            test_db.add(user2)
            test_db.commit()
            
            order1 = Order(
                user_id=test_user.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=datetime.utcnow(),
                status=OrderStatus.PAID,
                total_price=100.0,
                payment_time=datetime.utcnow()
            )
            order2 = Order(
                user_id=user2.id,
                court_id=test_court.id,
                time_slot_id=test_slot.id,
                booking_date=datetime.utcnow(),
                status=OrderStatus.PAID,
                total_price=50.0,
                payment_time=datetime.utcnow()
            )
            test_db.add_all([order1, order2])
            test_db.commit()
            
            response = client.get(
                "/api/statistics/top-users?limit=1",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert len(data) == 1
            assert data[0]["username"] == "testuser"
            assert data[0]["total_spent"] == 100.0
