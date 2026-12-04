import os
from pathlib import Path
from uuid import UUID, uuid4

from app.config.config import settings


def store_original(tenant_id: UUID, content: bytes) -> Path:
    directory = Path(settings.STORAGE_DIR).resolve() / str(tenant_id)
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / f"{uuid4()}.bin"
    temporary = target.with_suffix(".tmp")
    try:
        with os.fdopen(os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "wb") as file:
            file.write(content)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, target)
    except Exception:
        temporary.unlink(missing_ok=True)
        raise
    return target
