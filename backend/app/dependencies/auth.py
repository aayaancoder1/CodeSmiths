from dataclasses import dataclass
from datetime import UTC, datetime

import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.context import set_current_tenant_id
from app.db.session import get_db_session
from app.models.auth import AuthSession, Tenant, User
from app.services.auth_tokens import decode_token

bearer = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


async def session_token(request: Request, bearer_token: str | None = Depends(bearer)) -> str | None:
    if bearer_token:
        return bearer_token
    token = request.cookies.get("codesmiths_session")
    if token and request.method not in {"GET", "HEAD", "OPTIONS"}:
        from app.config.config import settings

        if request.headers.get("origin") != settings.FRONTEND_ORIGIN:
            raise HTTPException(status_code=403, detail="Request origin is not allowed")
    return token


@dataclass(frozen=True)
class Identity:
    user: User
    tenant: Tenant
    session: AuthSession


async def get_current_identity(token: str | None = Depends(session_token), db: AsyncSession = Depends(get_db_session)) -> Identity:
    unauthorized = HTTPException(status_code=401, detail="Valid sign-in required", headers={"WWW-Authenticate": "Bearer"})
    if not token:
        raise unauthorized
    try:
        user_id, session_id = decode_token(token)
    except (jwt.InvalidTokenError, ValueError):
        raise unauthorized from None
    result = await db.execute(
        select(User, Tenant, AuthSession)
        .join(Tenant, Tenant.id == User.tenant_id)
        .join(AuthSession, AuthSession.user_id == User.id)
        .where(User.id == user_id, AuthSession.id == session_id, AuthSession.tenant_id == Tenant.id)
    )
    row = result.one_or_none()
    if not row:
        raise unauthorized
    user, tenant, session = row
    if not user.is_active or not tenant.is_active or session.revoked_at or session.expires_at <= datetime.now(UTC):
        raise unauthorized
    set_current_tenant_id(tenant.id)
    return Identity(user=user, tenant=tenant, session=session)
