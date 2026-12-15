from uuid import uuid4

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth import (
    create_access_token,
    hash_password,
    verify_password,
    current_user,
)
from ..database import get_db
from ..errors import ApiError, ok
from ..models import User
from ..schemas import RegisterInput, LoginInput

router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "createdAt": user.createdAt.isoformat(),
    }

@router.post("/register", status_code=201)
def register(
    payload: RegisterInput,
    db: Session = Depends(get_db),
):
    email = str(payload.email).lower()

    existing_user = db.query(User).filter(
        func.lower(User.email) == email
    ).first()

    if existing_user:
        raise ApiError(
            409,
            "CONFLICT",
            "An account with this email already exists.",
        )

    user = User(
        id=f"usr_{uuid4().hex}",
        email=email,
        password_hash=hash_password(payload.password),
        role="user",
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except Exception:
        db.rollback()
        raise

    return ok(
        "Account created successfully.",
        serialize_user(user),
    )

@router.post("/login")
def login(
    payload: LoginInput,
    db: Session = Depends(get_db),
):
    email = str(payload.email).lower()

    user = db.query(User).filter(
        func.lower(User.email) == email
    ).first()

    if user is None or not verify_password(
        payload.password,
        user.password_hash,
    ):
        raise ApiError(
            401,
            "UNAUTHORIZED",
            "Incorrect email or password.",
        )

    token = create_access_token(user)

    return ok(
        "Login successful.",
        {
            "access_token": token,
            "token_type": "bearer",
            "user": serialize_user(user),
        },
    )

@router.get("/me")
def get_me(
    user_data: dict = Depends(current_user),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(
        User.id == user_data["id"]
    ).first()

    if user is None:
        raise ApiError(404, "NOT_FOUND", "User not found.")

    return ok(
        "User retrieved successfully.",
        serialize_user(user),
    )