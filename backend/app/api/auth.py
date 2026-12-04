from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.config.config import settings
from app.db.session import get_db_session
from app.dependencies.auth import Identity, get_current_identity
from app.models.auth import AuthSession, Role, Tenant, User
from app.services.auth_tokens import hash_password, issue_token, verify_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    workspace_name: str = Field(min_length=2, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime


class AccountResponse(BaseModel):
    user_id: str
    email: EmailStr
    workspace_id: str
    workspace_name: str


async def create_session(db: AsyncSession, user: User) -> TokenResponse:
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    session = AuthSession(tenant_id=user.tenant_id, user_id=user.id, expires_at=expires_at)
    db.add(session)
    await db.flush()
    return TokenResponse(access_token=issue_token(user.id, session.id, expires_at), expires_at=expires_at)


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(body: RegisterRequest, db: AsyncSession = Depends(get_db_session)):
    email = str(body.email).lower()
    name = body.workspace_name.strip()
    if len(name) < 2:
        raise HTTPException(status_code=422, detail="Workspace name is too short")
    password_hash = await run_in_threadpool(hash_password, body.password)
    try:
        tenant = Tenant(name=name)
        db.add(tenant)
        await db.flush()
        owner = Role(tenant_id=tenant.id, name="Owner", scopes=["admin:all"])
        user = User(tenant_id=tenant.id, email=email, password_hash=password_hash, roles=[owner])
        db.add(user)
        await db.flush()
        response = await create_session(db, user)
        await db.commit()
        return response
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Account or workspace already exists") from None


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db_session)):
    result = await db.execute(
        select(User).join(Tenant, Tenant.id == User.tenant_id)
        .where(func.lower(User.email) == str(body.email).lower(), User.is_active, Tenant.is_active)
    )
    user = result.scalar_one_or_none()
    if not user or not await run_in_threadpool(verify_password, body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    response = await create_session(db, user)
    await db.commit()
    return response


@router.get("/me", response_model=AccountResponse)
async def me(identity: Identity = Depends(get_current_identity)):
    return AccountResponse(
        user_id=str(identity.user.id), email=identity.user.email,
        workspace_id=str(identity.tenant.id), workspace_name=identity.tenant.name,
    )


@router.post("/logout", status_code=204)
async def logout(identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    identity.session.revoked_at = datetime.now(UTC)
    await db.commit()
