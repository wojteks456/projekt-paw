from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth_utils import get_current_user, hash_password, verify_password
from database import get_db
from models import User
from schemas import UserLogin, UserRegister, UserResponse

router = APIRouter(prefix="/api/auth", tags=["Autoryzacja"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(data: UserRegister, db: AsyncSession = Depends(get_db)):
    exists = (
        await db.execute(
            select(User).where((User.email == data.email.lower()) | (User.username == data.username))
        )
    ).scalar_one_or_none()
    if exists:
        raise HTTPException(status_code=409, detail="Użytkownik o takim emailu lub loginie już istnieje.")

    user = User(
        username=data.username,
        email=data.email.lower(),
        password_hash=hash_password(data.password),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=UserResponse)
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.email == data.email.lower()))).scalar_one_or_none()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Nieprawidłowy email lub hasło.")
    return user


@router.get("/me", response_model=UserResponse)
async def me(current_user: User = Depends(get_current_user)):
    return current_user