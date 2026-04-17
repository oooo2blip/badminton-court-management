import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Base, get_db
from models import User, UserRole, Court, CourtStatus, TimeSlot, Order, OrderStatus
from auth import get_password_hash

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

@pytest.fixture(scope="function")
def test_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def app(test_db):
    from main import app as fastapi_app
    fastapi_app.dependency_overrides[get_db] = override_get_db
    yield fastapi_app
    fastapi_app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def client(app):
    return TestClient(app)

@pytest.fixture(scope="function")
def test_user(test_db):
    user = User(
        username="testuser",
        password_hash=get_password_hash("testpassword"),
        email="testuser@example.com",
        phone="13800138000",
        role=UserRole.USER
    )
    test_db.add(user)
    test_db.commit()
    test_db.refresh(user)
    return user

@pytest.fixture(scope="function")
def test_admin(test_db):
    admin = User(
        username="admin",
        password_hash=get_password_hash("admin123"),
        email="admin@example.com",
        role=UserRole.ADMIN
    )
    test_db.add(admin)
    test_db.commit()
    test_db.refresh(admin)
    return admin

@pytest.fixture(scope="function")
def user_token(client, test_user):
    response = client.post(
        "/api/auth/login",
        data={"username": "testuser", "password": "testpassword"}
    )
    return response.json()["access_token"]

@pytest.fixture(scope="function")
def admin_token(client, test_admin):
    response = client.post(
        "/api/auth/login",
        data={"username": "admin", "password": "admin123"}
    )
    return response.json()["access_token"]

@pytest.fixture(scope="function")
def test_court(test_db):
    court = Court(
        name="场地1",
        description="测试场地",
        price_per_hour=50.0,
        status=CourtStatus.AVAILABLE
    )
    test_db.add(court)
    test_db.commit()
    test_db.refresh(court)
    return court

@pytest.fixture(scope="function")
def test_slot(test_db, test_court):
    slot = TimeSlot(
        court_id=test_court.id,
        start_time="09:00",
        end_time="10:00",
        price=50.0,
        is_active=1
    )
    test_db.add(slot)
    test_db.commit()
    test_db.refresh(slot)
    return slot

@pytest.fixture(scope="function")
def test_order(test_db, test_user, test_court, test_slot):
    from datetime import datetime
    order = Order(
        user_id=test_user.id,
        court_id=test_court.id,
        time_slot_id=test_slot.id,
        booking_date=datetime.utcnow(),
        status=OrderStatus.PENDING,
        total_price=50.0
    )
    test_db.add(order)
    test_db.commit()
    test_db.refresh(order)
    return order
