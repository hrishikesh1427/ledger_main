from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_async_session
from app.schemas.auth import (
    GoogleAuthURL,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
)
from app.services import auth_service
from app.auth.google_oauth import get_google_auth_url, exchange_google_code

router = APIRouter()


@router.post("/register", response_model=TokenResponse)
async def register(data: RegisterRequest, db: AsyncSession = Depends(get_async_session)):
    return await auth_service.register(db, data)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, db: AsyncSession = Depends(get_async_session)):
    return await auth_service.login(db, data)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(data: RefreshRequest, db: AsyncSession = Depends(get_async_session)):
    return await auth_service.refresh_token(db, data.refresh_token)


@router.get("/google", response_model=GoogleAuthURL)
async def google_auth():
    return {"url": get_google_auth_url()}


@router.get("/google/callback", response_model=TokenResponse)
async def google_callback(code: str, db: AsyncSession = Depends(get_async_session)):
    google_user = await exchange_google_code(code)
    return await auth_service.google_login(db, google_user)
