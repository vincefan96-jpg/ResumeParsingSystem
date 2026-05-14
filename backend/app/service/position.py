from sqlalchemy.orm import Session
from app.repository.position import PositionRepository
from app.schema.position import PositionCreate, PositionResponse
from app.utils.redis import redis_client
from fastapi import HTTPException, status
from uuid import UUID
from typing import List

POSITION_CACHE_EXPIRE_SECONDS = 600


class PositionService:
    def __init__(self, db: Session):
        self.position_repo = PositionRepository(db)

    def create_position(self, user_id: UUID, position_create: PositionCreate) -> PositionResponse:
        position = self.position_repo.create_position(user_id, position_create)
        self._invalidate_user_positions_cache(user_id)
        return PositionResponse.from_orm(position)

    def get_position(self, position_id: UUID) -> PositionResponse:
        cache_key = f"position:{position_id}"
        cached_data = redis_client.get(cache_key)
        if cached_data:
            return PositionResponse(**cached_data)

        position = self.position_repo.get_position_by_id(position_id)
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="职位不存在"
            )
        response = PositionResponse.from_orm(position)
        redis_client.set(cache_key, response.model_dump(mode='json'), expire=POSITION_CACHE_EXPIRE_SECONDS)
        return response

    def list_positions(self, user_id: UUID) -> List[PositionResponse]:
        cache_key = f"positions:user:{user_id}"
        cached_data = redis_client.get(cache_key)
        if cached_data:
            return [PositionResponse(**p) for p in cached_data]

        positions = self.position_repo.get_positions_by_user_id(user_id)
        result = [PositionResponse.from_orm(p) for p in positions]
        redis_client.set(cache_key, [p.model_dump(mode='json') for p in result], expire=POSITION_CACHE_EXPIRE_SECONDS)
        return result

    def update_position(self, position_id: UUID, **kwargs) -> PositionResponse:
        position = self.position_repo.get_position_by_id(position_id)
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="职位不存在"
            )
        updated_position = self.position_repo.update_position(position, **kwargs)
        redis_client.delete(f"position:{position_id}")
        self._invalidate_user_positions_cache(position.user_id)
        return PositionResponse.from_orm(updated_position)

    def delete_position(self, position_id: UUID) -> None:
        position = self.position_repo.get_position_by_id(position_id)
        if not position:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="职位不存在"
            )
        user_id = position.user_id
        self.position_repo.delete_position(position)
        redis_client.delete(f"position:{position_id}")
        self._invalidate_user_positions_cache(user_id)

    def search_positions(self, user_id: UUID, keyword: str) -> List[PositionResponse]:
        positions = self.position_repo.search_positions(user_id, keyword)
        return [PositionResponse.from_orm(p) for p in positions]

    def _invalidate_user_positions_cache(self, user_id: UUID) -> None:
        redis_client.delete(f"positions:user:{user_id}")
