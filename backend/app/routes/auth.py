from uuid import uuid4

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..auth import (
    create_access_token,
    current_user,
    hash_password,
    verify_password,
)
from ..database import get_db
from ..errors import ApiError, ok
from ..models import User
from ..schemas import LoginInput, RegisterInput

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])

def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "role": user.role,
        "createdAt": user.created_at.isoformat(),
    }

@router.post("/register", status_code=201)
def register(
    payload: RegisterInput,
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()

    existing_user = (
        db.query(User)
        .filter(func.lower(User.email) == email)
        .first()
    )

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

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()
        raise ApiError(
            409,
            "CONFLICT",
            "An account with this email already exists.",
        ) from None

    except Exception:
        db.rollback()
        raise

    # Match the login response so the frontend can establish a session
    # immediately after successful registration.
    token = create_access_token(user)

    return ok(
        "Account created successfully.",
        {
            "access_token": token,
            "token_type": "bearer",
            "user": serialize_user(user),
        },
    )


@router.post("/login")
def login(
    payload: LoginInput,
    db: Session = Depends(get_db),
):
    email = payload.email.strip().lower()

    user = (
        db.query(User)
        .filter(func.lower(User.email) == email)
        .first()
    )

    if not user or not verify_password(
        payload.password,
        user.password_hash,
    ):
        raise ApiError(
            401,
            "UNAUTHORIZED",
            "Invalid email or password.",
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
    current_user_data: dict = Depends(current_user),
    db: Session = Depends(get_db),
):
    user = (
        db.query(User)
        .filter(User.id == current_user_data["id"])
        .first()
    )

    if not user:
        raise ApiError(
            401,
            "UNAUTHORIZED",
            "User account no longer exists.",
        )

    return ok(
        "User retrieved successfully.",
        serialize_user(user),
    )