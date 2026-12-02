from uuid import uuid4

from app.config.config import settings
from app.services.file_storage import store_original


def test_original_is_saved_under_generated_tenant_path(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "STORAGE_DIR", str(tmp_path))
    tenant_id = uuid4()
    stored = store_original(tenant_id, b"synthetic original")
    assert stored.parent == tmp_path / str(tenant_id)
    assert stored.suffix == ".bin"
    assert stored.read_bytes() == b"synthetic original"
    assert not list(stored.parent.glob("*.tmp"))
