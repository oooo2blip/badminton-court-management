from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from database import get_db
from models import TimeSlot, Court, User
from schemas import TimeSlotCreate, TimeSlotUpdate, TimeSlotResponse
from auth import get_current_admin_user, get_current_user

router = APIRouter()

@router.get("/", response_model=List[TimeSlotResponse])
def get_slots(
    court_id: int = None,
    is_active: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    query = db.query(TimeSlot)
    if court_id:
        query = query.filter(TimeSlot.court_id == court_id)
    if is_active is not None:
        query = query.filter(TimeSlot.is_active == is_active)
    slots = query.order_by(TimeSlot.start_time).all()
    return slots

@router.get("/{slot_id}", response_model=TimeSlotResponse)
def get_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    slot = db.query(TimeSlot).filter(TimeSlot.id == slot_id).first()
    if not slot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="时段不存在"
        )
    return slot

@router.post("/", response_model=TimeSlotResponse, status_code=status.HTTP_201_CREATED)
def create_slot(
    slot_data: TimeSlotCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    court = db.query(Court).filter(Court.id == slot_data.court_id).first()
    if not court:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="场地不存在"
        )
    
    existing_slot = db.query(TimeSlot).filter(
        TimeSlot.court_id == slot_data.court_id,
        TimeSlot.start_time == slot_data.start_time,
        TimeSlot.end_time == slot_data.end_time
    ).first()
    if existing_slot:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该时段已存在"
        )
    
    new_slot = TimeSlot(
        court_id=slot_data.court_id,
        start_time=slot_data.start_time,
        end_time=slot_data.end_time,
        price=slot_data.price,
        is_active=1
    )
    
    db.add(new_slot)
    db.commit()
    db.refresh(new_slot)
    
    return new_slot

@router.put("/{slot_id}", response_model=TimeSlotResponse)
def update_slot(
    slot_id: int,
    slot_data: TimeSlotUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    slot = db.query(TimeSlot).filter(TimeSlot.id == slot_id).first()
    if not slot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="时段不存在"
        )
    
    update_data = slot_data.dict(exclude_unset=True)
    
    if "start_time" in update_data or "end_time" in update_data:
        start_time = update_data.get("start_time", slot.start_time)
        end_time = update_data.get("end_time", slot.end_time)
        
        existing_slot = db.query(TimeSlot).filter(
            TimeSlot.court_id == slot.court_id,
            TimeSlot.start_time == start_time,
            TimeSlot.end_time == end_time,
            TimeSlot.id != slot_id
        ).first()
        if existing_slot:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该时段已存在"
            )
    
    for key, value in update_data.items():
        setattr(slot, key, value)
    
    db.commit()
    db.refresh(slot)
    
    return slot

@router.delete("/{slot_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_slot(
    slot_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin_user)
):
    slot = db.query(TimeSlot).filter(TimeSlot.id == slot_id).first()
    if not slot:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="时段不存在"
        )
    
    db.delete(slot)
    db.commit()
