from sqlalchemy.orm import Session
from app.model.user import User
from app.schema.user import UserCreate

class UserRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_by_email(self, email: str) -> User | None:
        return self.db.query(User).filter(User.email == email).first()
    
    def get_user_by_id(self, user_id: str) -> User | None:
        return self.db.query(User).filter(User.id == user_id).first()
    
    def create_user(self, user_create: UserCreate, password_hash: str) -> User:
        user = User(
            email=user_create.email,
            password_hash=password_hash,
            name=user_create.name,
            role="user"
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def update_user(self, user: User, **kwargs) -> User:
        for key, value in kwargs.items():
            setattr(user, key, value)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def delete_user(self, user: User) -> None:
        self.db.delete(user)
        self.db.commit()
