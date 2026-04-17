from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import Court, CourtStatus, User
from schemas import CourtCreate, CourtUpdate, CourtResponse
from auth import get_current_admin_user, get_current_user

router = APIRouter()

@router.get("/", response_model=List[CourtResponse])
def get_courts(
    status: CourtStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(Court)
    if status:
        query = query.filter(Court.status == status)
    courts = query.all()
    return courts

@router.get("/{court_id}", response_model=CourtResponse)
def get_court(
    court_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    court = db.query(Court).filter(Court.id == court_id).first()
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="场地不存在"
        )
    return court

@router.post("/", response_model=CourtResponse, status_code=status.HTTP_201_CREATED)
def create_court(
    court_data: CourtCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    existing_court = db.query(Court).filter(Court.name == court_data.name).first()
    if existing_court:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="场地名称已存在"
        )
    
    new_court = Court(
        name=court_data.name,
        description=court_data.description,
        price_per_hour=court_data.price_per_hour,
        status=CourtStatus.AVAILABLE
    )
    
    db.add(new_court)
    db.commit()
    db.refresh(new_court)
    
    return new_court

@router.put("/{court_id}", response_model=CourtResponse)
def update_court(
    court_id: int,
    court_data: CourtUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    court = db.query(Court).filter(Court.id == court_id).first()
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="场地不存在"
        )
    
    update_data = court_data.dict(exclude_unset=True)
    
    if "name" in update_data:
        existing_court = db.query(Court).filter(
            Court.name == update_data["name"],
            Court.id != court_id
        ).first()
        if existing_court:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="场地名称已存在"
            )
    
    for key, value in update_data.items():
        setattr(court, key, value)
    
    db.commit()
    db.refresh(court)
    
    return court

@router.delete("/{court_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_court(
    court_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    court = db.query(Court).filter(Court.id == court_id).first()
    if not court:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="场地不存在"
        )
    
    db.delete(court)
    db.commit()
