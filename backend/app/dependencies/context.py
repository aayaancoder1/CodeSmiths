import uuid

from fastapi import Depends

from app.dependencies.auth import Identity, get_current_identity


async def get_tenant_id(identity: Identity = Depends(get_current_identity)) -> uuid.UUID:
    """Derive the tenant from the validated account session."""
    return identity.tenant.id


async def get_user_id(identity: Identity = Depends(get_current_identity)) -> uuid.UUID:
    """Derive the user from the validated account session."""
    return identity.user.id
