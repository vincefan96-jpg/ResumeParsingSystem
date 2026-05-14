from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.service.position import PositionService
from app.service.auth import AuthService
from app.schema.position import PositionCreate, PositionResponse
from typing import List
from uuid import UUID

router = APIRouter(prefix="/api/positions", tags=["positions"])

@router.post("/", response_model=PositionResponse, status_code=status.HTTP_201_CREATED)
def create_position(
    position_create: PositionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = PositionService(db)
    return service.create_position(current_user.id, position_create)

@router.get("/", response_model=List[PositionResponse])
def list_positions(
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = PositionService(db)
    return service.list_positions(current_user.id)

@router.get("/search", response_model=List[PositionResponse])
def search_positions(
    keyword: str = Query("", description="搜索关键词"),
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = PositionService(db)
    return service.search_positions(current_user.id, keyword)

@router.get("/{position_id}", response_model=PositionResponse)
def get_position(
    position_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = PositionService(db)
    return service.get_position(position_id)

@router.put("/{position_id}", response_model=PositionResponse)
def update_position(
    position_id: UUID,
    position_create: PositionCreate,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = PositionService(db)
    return service.update_position(position_id, **position_create.dict())

@router.delete("/{position_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_position(
    position_id: UUID,
    db: Session = Depends(get_db),
    current_user = Depends(AuthService.get_current_user_from_token)
):
    service = PositionService(db)
    service.delete_position(position_id)
