"""
app/routers/auth.py — Auth routes: register, login, refresh, me.
"""
from fastapi import APIRouter, Request

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.rate_limiter import limiter
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    RefreshRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
@limiter.limit("5/minute")
async def register(request: Request, body: RegisterRequest, db: DBDep):
    """Register a new parent account."""
    user = await auth_service.register_user(body.email, body.password, body.full_name, db)
    return user


@router.post("/login", response_model=LoginResponse)
@limiter.limit("10/minute")
async def login(request: Request, body: LoginRequest, db: DBDep):
    """Login and receive JWT tokens."""
    return await auth_service.login_user(body.email, body.password, db)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshRequest, db: DBDep):
    """Refresh access token using a valid refresh token."""
    return await auth_service.refresh_tokens(body.refresh_token, db)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUserDep):
    """Return the currently authenticated user."""
    return current_user
