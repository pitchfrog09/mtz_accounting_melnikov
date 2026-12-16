from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.postgres.database import get_session
from src.adapters.postgres.models import UserModel
from src.api.dependencies import get_current_user, require_roles
from src.api.schemas import UserCreate, UserLogin, UserResponse, TokenResponse
from src.api.security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    data: UserCreate,
    session: AsyncSession = Depends(get_session),
    _: UserModel = Depends(require_roles("Admin")),
):
    existing = await session.scalar(
        select(UserModel).where(UserModel.username == data.username)
    )
    if existing:
        raise HTTPException(status_code=409, detail="Username already exists")

    user = UserModel(
        username=data.username,
        full_name=data.full_name,
        role=data.role.value,
        hashed_password=hash_password(data.password),
    )
    session.add(user)
    await session.flush()
    await session.refresh(user)
    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    data: UserLogin,
    session: AsyncSession = Depends(get_session),
):
    user = await session.scalar(
        select(UserModel).where(UserModel.username == data.username)
    )
    if (
        not user
        or not user.hashed_password
        or not verify_password(data.password, user.hashed_password)
    ):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token(subject=str(user.id), role=user.role)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserResponse)
async def me(current_user: UserModel = Depends(get_current_user)):
    return current_user