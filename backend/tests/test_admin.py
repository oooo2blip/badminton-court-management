import pytest
from fastapi import status
from models import UserRole, OrderStatus

class TestAdmin:
    class TestGetUsers:
        def test_get_users_success(self, client, admin_token, test_user, test_admin):
            response = client.get(
                "/api/admin/users",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 2

        def test_get_users_non_admin_forbidden(self, client, user_token):
            response = client.get(
                "/api/admin/users",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_get_users_without_token(self, client):
            response = client.get("/api/admin/users")
            assert response.status_code == status.HTTP_401_UNAUTHORIZED

    class TestGetUserById:
        def test_get_user_by_id_success(self, client, admin_token, test_user):
            response = client.get(
                f"/api/admin/users/{test_user.id}",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == test_user.id
            assert data["username"] == "testuser"

        def test_get_user_by_id_not_found(self, client, admin_token):
            response = client.get(
                "/api/admin/users/9999",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND
            assert "用户不存在" in response.json()["detail"]

        def test_get_user_by_id_non_admin_forbidden(self, client, user_token, test_user):
            response = client.get(
                f"/api/admin/users/{test_user.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

    class TestUpdateUserRole:
        def test_update_user_role_success(self, client, admin_token, test_user):
            response = client.put(
                f"/api/admin/users/{test_user.id}/role?role=admin",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["role"] == "admin"

        def test_update_user_role_not_found(self, client, admin_token):
            response = client.put(
                "/api/admin/users/9999/role?role=admin",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_update_user_role_non_admin_forbidden(self, client, user_token, test_user):
            response = client.put(
                f"/api/admin/users/{test_user.id}/role?role=admin",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_update_user_role_invalid_role(self, client, admin_token, test_user):
            response = client.put(
                f"/api/admin/users/{test_user.id}/role?role=invalid",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    class TestDeleteUser:
        def test_delete_user_success(self, client, admin_token, test_user):
            response = client.delete(
                f"/api/admin/users/{test_user.id}",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_204_NO_CONTENT

        def test_delete_user_not_found(self, client, admin_token):
            response = client.delete(
                "/api/admin/users/9999",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_delete_user_self_forbidden(self, client, admin_token, test_admin):
            response = client.delete(
                f"/api/admin/users/{test_admin.id}",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "不能删除自己" in response.json()["detail"]

        def test_delete_user_non_admin_forbidden(self, client, user_token, test_user):
            response = client.delete(
                f"/api/admin/users/{test_user.id}",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

    class TestPendingOrders:
        def test_get_pending_orders_success(self, client, admin_token, test_order):
            response = client.get(
                "/api/admin/orders/pending",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert all(order["status"] == "pending" for order in data)

        def test_get_pending_orders_non_admin_forbidden(self, client, user_token):
            response = client.get(
                "/api/admin/orders/pending",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_get_pending_orders_empty(self, client, admin_token):
            response = client.get(
                "/api/admin/orders/pending",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data == []

    class TestCompleteOrder:
        def test_complete_order_success(self, client, test_db, admin_token, test_order):
            test_order.status = OrderStatus.PAID
            test_db.commit()
            
            response = client.put(
                f"/api/admin/orders/{test_order.id}/complete",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["status"] == "completed"

        def test_complete_order_not_found(self, client, admin_token):
            response = client.put(
                "/api/admin/orders/9999/complete",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND

        def test_complete_order_non_paid(self, client, admin_token, test_order):
            response = client.put(
                f"/api/admin/orders/{test_order.id}/complete",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "只有已支付的订单才能完成" in response.json()["detail"]

        def test_complete_order_non_admin_forbidden(self, client, user_token, test_order):
            response = client.put(
                f"/api/admin/orders/{test_order.id}/complete",
                headers={"Authorization": f"Bearer {user_token}"}
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN

        def test_complete_order_already_completed(self, client, test_db, admin_token, test_order):
            test_order.status = OrderStatus.COMPLETED
            test_db.commit()
            
            response = client.put(
                f"/api/admin/orders/{test_order.id}/complete",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST

        def test_complete_order_cancelled(self, client, test_db, admin_token, test_order):
            test_order.status = OrderStatus.CANCELLED
            test_db.commit()
            
            response = client.put(
                f"/api/admin/orders/{test_order.id}/complete",
                headers={"Authorization": f"Bearer {admin_token}"}
            )
            assert response.status_code == status.HTTP_400_BAD_REQUEST
