from sqlalchemy.orm import Session
from app.model.position import Position
from app.schema.position import PositionCreate
from uuid import UUID
from typing import List

class PositionRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_position_by_id(self, position_id: UUID) -> Position | None:
        return self.db.query(Position).filter(Position.id == position_id).first()
    
    def get_positions_by_user_id(self, user_id: UUID) -> List[Position]:
        return self.db.query(Position).filter(Position.user_id == user_id).all()
    
    def create_position(self, user_id: UUID, position_create: PositionCreate) -> Position:
        position = Position(
            user_id=user_id,
            title=position_create.title,
            company=position_create.company,
            description=position_create.description,
            requirements=position_create.requirements
        )
        self.db.add(position)
        self.db.commit()
        self.db.refresh(position)
        return position
    
    def update_position(self, position: Position, **kwargs) -> Position:
        for key, value in kwargs.items():
            setattr(position, key, value)
        self.db.commit()
        self.db.refresh(position)
        return position
    
    def delete_position(self, position: Position) -> None:
        self.db.delete(position)
        self.db.commit()
    
    def search_positions(self, user_id: UUID, keyword: str) -> List[Position]:
        return self.db.query(Position).filter(
            Position.user_id == user_id,
            Position.title.ilike(f'%{keyword}%')
        ).all()
