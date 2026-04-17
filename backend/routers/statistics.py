from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from database import get_db
from models import User, Order, OrderStatus
from schemas import StatisticsResponse
from auth import get_current_admin_user

router = APIRouter()

@router.get("/overview", response_model=StatisticsResponse)
def get_overview_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    total_orders = db.query(func.count(Order.id)).scalar()
    
    total_revenue = db.query(func.sum(Order.total_price)).filter(
        Order.status.in_([OrderStatus.PAID, OrderStatus.COMPLETED])
    ).scalar() or 0
    
    pending_orders = db.query(func.count(Order.id)).filter(
        Order.status == OrderStatus.PENDING
    ).scalar()
    
    completed_orders = db.query(func.count(Order.id)).filter(
        Order.status == OrderStatus.COMPLETED
    ).scalar()
    
    cancelled_orders = db.query(func.count(Order.id)).filter(
        Order.status == OrderStatus.CANCELLED
    ).scalar()
    
    active_users = db.query(func.count(User.id)).filter(
        User.id.in_(db.query(Order.user_id).distinct())
    ).scalar()
    
    return StatisticsResponse(
        total_orders=total_orders,
        total_revenue=total_revenue,
        pending_orders=pending_orders,
        completed_orders=completed_orders,
        cancelled_orders=cancelled_orders,
        active_users=active_users
    )

@router.get("/daily")
def get_daily_statistics(
    days: int = 7,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    daily_stats = db.query(
        func.date(Order.created_at).label('date'),
        func.count(Order.id).label('order_count'),
        func.sum(Order.total_price).label('revenue')
    ).filter(
        Order.created_at >= start_date,
        Order.status.in_([OrderStatus.PAID, OrderStatus.COMPLETED])
    ).group_by(
        func.date(Order.created_at)
    ).order_by(
        func.date(Order.created_at)
    ).all()
    
    result = []
    for stat in daily_stats:
        date_value = stat.date
        if date_value:
            if isinstance(date_value, str):
                date_str = date_value
            else:
                date_str = date_value.isoformat()
        else:
            date_str = None
        result.append({
            "date": date_str,
            "order_count": stat.order_count,
            "revenue": stat.revenue or 0
        })
    
    return result

@router.get("/top-users")
def get_top_users(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    top_users = db.query(
        User.id,
        User.username,
        User.email,
        func.count(Order.id).label('order_count'),
        func.sum(Order.total_price).label('total_spent')
    ).join(
        Order, User.id == Order.user_id
    ).filter(
        Order.status.in_([OrderStatus.PAID, OrderStatus.COMPLETED])
    ).group_by(
        User.id
    ).order_by(
        func.sum(Order.total_price).desc()
    ).limit(limit).all()
    
    result = []
    for user in top_users:
        result.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "order_count": user.order_count,
            "total_spent": user.total_spent or 0
        })
    
    return result
