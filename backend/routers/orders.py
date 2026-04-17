from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from database import get_db
from models import Order, Court, TimeSlot, User, OrderStatus, CourtStatus
from schemas import OrderCreate, OrderResponse, OrderDetailResponse
from auth import get_current_user, get_current_admin_user

router = APIRouter()

@router.get("/", response_model=List[OrderDetailResponse])
def get_orders(
    status: OrderStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Order)
    
    if current_user.role != "admin":
        query = query.filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    orders = query.order_by(Order.created_at.desc()).all()
    return orders

@router.get("/{order_id}", response_model=OrderDetailResponse)
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if current_user.role != "admin" and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该订单"
        )
    
    return order

@router.post("/", response_model=OrderResponse, status_code=status.HTTP_201_CREATED)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    court = db.query(Court).filter(Court.id == order_data.court_id).first()
    if not court:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="场地不存在"
        )
    
    if court.status != CourtStatus.AVAILABLE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该场地当前不可用"
        )
    
    time_slot = db.query(TimeSlot).filter(TimeSlot.id == order_data.time_slot_id).first()
    if not time_slot:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="时段不存在"
        )
    
    if time_slot.court_id != order_data.court_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该时段不属于此场地"
        )
    
    if not time_slot.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该时段已停用"
        )
    
    existing_order = db.query(Order).filter(
        Order.court_id == order_data.court_id,
        Order.time_slot_id == order_data.time_slot_id,
        Order.booking_date == order_data.booking_date,
        Order.status.in_([OrderStatus.PENDING, OrderStatus.PAID])
    ).first()
    
    if existing_order:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该时段已被预约"
        )
    
    total_price = time_slot.price
    
    new_order = Order(
        user_id=current_user.id,
        court_id=order_data.court_id,
        time_slot_id=order_data.time_slot_id,
        booking_date=order_data.booking_date,
        status=OrderStatus.PENDING,
        total_price=total_price,
        notes=order_data.notes
    )
    
    db.add(new_order)
    db.commit()
    db.refresh(new_order)
    
    return new_order

@router.post("/{order_id}/pay", response_model=OrderResponse)
def pay_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权支付该订单"
        )
    
    if order.status != OrderStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单状态不允许支付"
        )
    
    order.status = OrderStatus.PAID
    order.payment_time = datetime.utcnow()
    
    db.commit()
    db.refresh(order)
    
    return order

@router.post("/{order_id}/cancel", response_model=OrderResponse)
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    if current_user.role != "admin" and order.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权取消该订单"
        )
    
    if order.status not in [OrderStatus.PENDING, OrderStatus.PAID]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="订单状态不允许取消"
        )
    
    order.status = OrderStatus.CANCELLED
    order.cancelled_time = datetime.utcnow()
    order.cancelled_by = current_user.id
    
    db.commit()
    db.refresh(order)
    
    return order
