from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.concurrency import run_in_threadpool

from app.config.config import settings
from app.db.session import get_db_session
from app.dependencies.auth import Identity, get_current_identity
from app.models.auth import AuthSession, Role, Tenant, User, WorkspaceInvitation
from app.permissions.engine import PermissionEngine
from app.repositories.permission import PermissionRepository
from app.services.auth_tokens import hash_password, issue_token, verify_password
from app.services.auth_rate_limit import (
    clear_login_attempts, limit_invitation_acceptance_attempts,
    limit_invitation_attempts, limit_login_attempts,
    limit_registration_attempts, limit_password_change_attempts,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    workspace_name: str = Field(min_length=2, max_length=255)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str = Field(min_length=12, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime


class AccountResponse(BaseModel):
    user_id: str
    email: EmailStr
    workspace_id: str
    workspace_name: str
    is_owner: bool


class InvitationInput(BaseModel):
    email: EmailStr


class InvitationResponse(BaseModel):
    id: UUID
    email: EmailStr
    invitation_code: str
    expires_at: datetime


class PendingInvitationResponse(BaseModel):
    id: UUID
    email: EmailStr
    expires_at: datetime


class AcceptInvitationInput(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)
    invitation_code: str = Field(min_length=20, max_length=200)


class MemberResponse(BaseModel):
    user_id: str
    email: EmailStr
    is_owner: bool


async def require_owner(identity: Identity, db: AsyncSession) -> None:
    scopes = await PermissionEngine(PermissionRepository(db)).get_user_roles_and_scopes(identity.user.id, db)
    if "admin:all" not in scopes:
        raise HTTPException(status_code=403, detail="Workspace owner access required")


async def create_session(db: AsyncSession, user: User) -> TokenResponse:
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    session = AuthSession(tenant_id=user.tenant_id, user_id=user.id, expires_at=expires_at)
    db.add(session)
    await db.flush()
    return TokenResponse(access_token=issue_token(user.id, session.id, expires_at), expires_at=expires_at)


def set_session_cookie(response: Response, token: TokenResponse) -> None:
    response.set_cookie(
        "codesmiths_session", token.access_token,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        httponly=True, secure=settings.ENVIRONMENT == "production",
        samesite="strict", path="/",
    )


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(body: RegisterRequest, request: Request, http_response: Response, db: AsyncSession = Depends(get_db_session)):
    await limit_registration_attempts(request, str(body.email))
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
        token_response = await create_session(db, user)
        await db.commit()
        set_session_cookie(http_response, token_response)
        return token_response
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Account or workspace already exists") from None


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, request: Request, http_response: Response, db: AsyncSession = Depends(get_db_session)):
    await limit_login_attempts(request, str(body.email))
    result = await db.execute(
        select(User).join(Tenant, Tenant.id == User.tenant_id)
        .where(func.lower(User.email) == str(body.email).lower(), User.is_active, Tenant.is_active)
    )
    user = result.scalar_one_or_none()
    if not user or not await run_in_threadpool(verify_password, body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    await clear_login_attempts(request, str(body.email))
    token_response = await create_session(db, user)
    await db.commit()
    set_session_cookie(http_response, token_response)
    return token_response


@router.get("/me", response_model=AccountResponse)
async def me(identity: Identity = Depends(get_current_identity)):
    return AccountResponse(
        user_id=str(identity.user.id), email=identity.user.email,
        workspace_id=str(identity.tenant.id), workspace_name=identity.tenant.name,
        is_owner=any(role.tenant_id == identity.tenant.id and "admin:all" in role.scopes for role in identity.user.roles),
    )


@router.post("/logout", status_code=204)
async def logout(http_response: Response, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    identity.session.revoked_at = datetime.now(UTC)
    await db.commit()
    http_response.delete_cookie("codesmiths_session", path="/")


@router.post("/rotate", response_model=TokenResponse)
async def rotate_session(http_response: Response, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    revoked_at = (await db.execute(
        select(AuthSession.revoked_at).where(
            AuthSession.id == identity.session.id,
            AuthSession.tenant_id == identity.tenant.id,
            AuthSession.user_id == identity.user.id,
        ).with_for_update()
    )).scalar_one()
    if revoked_at is not None:
        raise HTTPException(status_code=401, detail="Session expired or revoked")
    identity.session.revoked_at = datetime.now(UTC)
    token_response = await create_session(db, identity.user)
    await db.commit()
    set_session_cookie(http_response, token_response)
    return token_response


@router.post("/change-password", status_code=204)
async def change_password(body: ChangePasswordRequest, request: Request, http_response: Response,
                          identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    await limit_password_change_attempts(request, str(identity.user.id))
    if not await run_in_threadpool(verify_password, body.current_password, identity.user.password_hash):
        raise HTTPException(status_code=401, detail="Current password is incorrect")
    identity.user.password_hash = await run_in_threadpool(hash_password, body.new_password)
    await db.execute(update(AuthSession).where(
        AuthSession.tenant_id == identity.tenant.id, AuthSession.user_id == identity.user.id,
        AuthSession.revoked_at.is_(None),
    ).values(revoked_at=datetime.now(UTC)))
    await db.commit()
    http_response.delete_cookie("codesmiths_session", path="/")


@router.post("/invitations", response_model=InvitationResponse, status_code=201)
async def create_invitation(body: InvitationInput, request: Request, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    await require_owner(identity, db)
    await limit_invitation_attempts(request, str(body.email))
    email = str(body.email).lower()
    if (await db.execute(select(User.id).where(func.lower(User.email) == email))).scalar_one_or_none():
        raise HTTPException(status_code=409, detail="An account already uses this email")
    code = token_urlsafe(32)
    now = datetime.now(UTC)
    expires = now + timedelta(hours=24)
    await db.execute(update(WorkspaceInvitation).where(
        WorkspaceInvitation.tenant_id == identity.tenant.id,
        WorkspaceInvitation.email == email,
        WorkspaceInvitation.used_at.is_(None),
        WorkspaceInvitation.revoked_at.is_(None),
    ).values(revoked_at=now))
    invitation = WorkspaceInvitation(tenant_id=identity.tenant.id, email=email, token_hash=sha256(code.encode()).hexdigest(), created_by=identity.user.id, expires_at=expires)
    db.add(invitation)
    await db.commit()
    return InvitationResponse(id=invitation.id, email=email, invitation_code=code, expires_at=expires)


@router.get("/invitations", response_model=list[PendingInvitationResponse])
async def list_invitations(identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    await require_owner(identity, db)
    pending = (await db.execute(select(WorkspaceInvitation).where(
        WorkspaceInvitation.tenant_id == identity.tenant.id,
        WorkspaceInvitation.used_at.is_(None),
        WorkspaceInvitation.revoked_at.is_(None),
        WorkspaceInvitation.expires_at > datetime.now(UTC),
    ).order_by(WorkspaceInvitation.created_at.desc()).limit(100))).scalars().all()
    return [PendingInvitationResponse(id=item.id, email=item.email, expires_at=item.expires_at) for item in pending]


@router.delete("/invitations/{invitation_id}", status_code=204)
async def revoke_invitation(invitation_id: UUID, identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    await require_owner(identity, db)
    invitation = (await db.execute(select(WorkspaceInvitation).where(
        WorkspaceInvitation.id == invitation_id,
        WorkspaceInvitation.tenant_id == identity.tenant.id,
    ).with_for_update())).scalar_one_or_none()
    if not invitation:
        raise HTTPException(status_code=404, detail="Invitation not found")
    if invitation.used_at or invitation.revoked_at or invitation.expires_at <= datetime.now(UTC):
        raise HTTPException(status_code=409, detail="Invitation is no longer pending")
    invitation.revoked_at = datetime.now(UTC)
    await db.commit()


@router.post("/accept-invitation", response_model=TokenResponse, status_code=201)
async def accept_invitation(body: AcceptInvitationInput, request: Request, http_response: Response, db: AsyncSession = Depends(get_db_session)):
    await limit_invitation_acceptance_attempts(request, str(body.email))
    email = str(body.email).lower()
    digest = sha256(body.invitation_code.encode()).hexdigest()
    invitation = (await db.execute(select(WorkspaceInvitation).where(WorkspaceInvitation.token_hash == digest).with_for_update())).scalar_one_or_none()
    if not invitation or invitation.email != email or invitation.used_at or invitation.revoked_at or invitation.expires_at <= datetime.now(UTC):
        raise HTTPException(status_code=400, detail="Invitation is invalid or expired")
    tenant = (await db.execute(select(Tenant).where(Tenant.id == invitation.tenant_id, Tenant.is_active.is_(True)))).scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=400, detail="Invitation is invalid or expired")
    if (await db.execute(select(User.id).where(func.lower(User.email) == email))).scalar_one_or_none():
        raise HTTPException(status_code=409, detail="An account already uses this email")
    role = (await db.execute(select(Role).where(Role.tenant_id == tenant.id, Role.name == "Member"))).scalar_one_or_none()
    if role is None:
        role = Role(tenant_id=tenant.id, name="Member", scopes=[])
    user = User(tenant_id=tenant.id, email=email, password_hash=await run_in_threadpool(hash_password, body.password), roles=[role])
    db.add(user)
    invitation.used_at = datetime.now(UTC)
    try:
        await db.flush()
        token_response = await create_session(db, user)
        await db.commit()
        set_session_cookie(http_response, token_response)
        return token_response
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="An account already uses this email") from None


@router.get("/members", response_model=list[MemberResponse])
async def list_members(identity: Identity = Depends(get_current_identity), db: AsyncSession = Depends(get_db_session)):
    await require_owner(identity, db)
    users = (await db.execute(select(User).where(User.tenant_id == identity.tenant.id, User.is_active.is_(True)).order_by(User.email))).scalars().all()
    return [MemberResponse(user_id=str(user.id), email=user.email,
                           is_owner=any(role.tenant_id == identity.tenant.id and "admin:all" in role.scopes for role in user.roles)) for user in users]
