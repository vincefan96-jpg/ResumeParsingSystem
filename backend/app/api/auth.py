from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.service.auth import AuthService
from app.schema.user import UserCreate, UserResponse, LoginRequest, TokenResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_create: UserCreate, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.register(user_create)

@router.post("/login", response_model=TokenResponse)
def login(login_request: LoginRequest, db: Session = Depends(get_db)):
    service = AuthService(db)
    return service.login(login_request)

@router.get("/me", response_model=UserResponse)
def get_current_user(token: str = Depends(AuthService.get_current_user_from_token)):
    return token
