from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from models import UserRole, OrderStatus, CourtStatus

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None

class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=50)

class UserLogin(BaseModel):
    username: str
    password: str

class UserResponse(UserBase):
    id: int
    role: UserRole
    created_at: datetime

    class Config:
        from_attributes = True
        use_enum_values = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class CourtBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price_per_hour: float = Field(..., gt=0)

class CourtCreate(CourtBase):
    pass

class CourtUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price_per_hour: Optional[float] = Field(None, gt=0)
    status: Optional[CourtStatus] = None

class CourtResponse(CourtBase):
    id: int
    status: CourtStatus
    created_at: datetime

    class Config:
        from_attributes = True
        use_enum_values = True

class TimeSlotBase(BaseModel):
    start_time: str = Field(..., pattern=r'^\d{2}:\d{2}$')
    end_time: str = Field(..., pattern=r'^\d{2}:\d{2}$')
    price: float = Field(..., gt=0)

class TimeSlotCreate(TimeSlotBase):
    court_id: int

class TimeSlotUpdate(BaseModel):
    start_time: Optional[str] = Field(None, pattern=r'^\d{2}:\d{2}$')
    end_time: Optional[str] = Field(None, pattern=r'^\d{2}:\d{2}$')
    price: Optional[float] = Field(None, gt=0)
    is_active: Optional[int] = None

class TimeSlotResponse(TimeSlotBase):
    id: int
    court_id: int
    is_active: int
    created_at: datetime

    class Config:
        from_attributes = True

class OrderBase(BaseModel):
    court_id: int
    time_slot_id: int
    booking_date: datetime
    notes: Optional[str] = Field(None, max_length=500)

class OrderCreate(OrderBase):
    pass

class OrderResponse(OrderBase):
    id: int
    user_id: int
    status: OrderStatus
    total_price: float
    payment_time: Optional[datetime] = None
    cancelled_time: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True
        use_enum_values = True

class OrderDetailResponse(OrderResponse):
    user: Optional[UserResponse] = None
    court: Optional[CourtResponse] = None
    time_slot: Optional[TimeSlotResponse] = None

class StatisticsResponse(BaseModel):
    total_orders: int
    total_revenue: float
    pending_orders: int
    completed_orders: int
    cancelled_orders: int
    active_users: int
