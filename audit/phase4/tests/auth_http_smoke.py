"""Run against the disposable local API after applying migrations."""
import os
from pathlib import Path
from secrets import token_urlsafe
from uuid import uuid4

import httpx

base = os.getenv("P4_API_BASE_URL", "http://127.0.0.1:18002")
suffix = uuid4().hex
email = f"phase4-{suffix}@example.com"
password = token_urlsafe(24)
workspace = f"Phase 4 fixture {suffix}"

with httpx.Client(base_url=base, timeout=10) as client:
    registered = client.post("/auth/register", json={"email": email, "password": password, "workspace_name": workspace})
    assert registered.status_code == 201, (registered.status_code, registered.text)
    token = registered.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    account = client.get("/auth/me", headers=headers)
    assert account.status_code == 200 and account.json()["email"] == email
    assert account.json()["workspace_name"] == workspace
    assert client.get("/auth/me").status_code == 401
    assert client.post("/auth/login", json={"email": email, "password": "wrong password"}).status_code == 401
    signed_in = client.post("/auth/login", json={"email": email.upper(), "password": password})
    assert signed_in.status_code == 200, (signed_in.status_code, signed_in.text)
    second_token = signed_in.json()["access_token"]
    assert client.post("/auth/logout", headers=headers).status_code == 204
    assert client.get("/auth/me", headers=headers).status_code == 401
    assert client.get("/auth/me", headers={"Authorization": f"Bearer {second_token}"}).status_code == 200
    assert client.post("/auth/register", json={"email": email.upper(), "password": password, "workspace_name": f"Other {suffix}"}).status_code == 409
    other = client.post("/auth/register", json={"email": f"other-{suffix}@example.com", "password": password, "workspace_name": f"Other {suffix}"})
    assert other.status_code == 201
    other_workspace = client.get("/auth/me", headers={"Authorization": f"Bearer {other.json()['access_token']}"}).json()["workspace_id"]
    other_headers = {"Authorization": f"Bearer {other.json()['access_token']}"}
    asserted = client.get("/auth/me", headers={"Authorization": f"Bearer {second_token}", "X-Tenant-ID": other_workspace})
    assert asserted.status_code == 200 and asserted.json()["workspace_id"] == account.json()["workspace_id"]
    assert client.get("/documents", headers={"X-Tenant-ID": other_workspace, "X-User-ID": account.json()["user_id"]}).status_code == 401
    own_documents = client.get("/documents", headers={"Authorization": f"Bearer {second_token}", "X-Tenant-ID": other_workspace})
    assert own_documents.status_code == 200 and own_documents.json() == []
    first_upload = client.post("/documents/upload", headers={"Authorization": f"Bearer {second_token}"}, files={"file": ("notes.txt", b"First isolated note", "text/plain")})
    assert first_upload.status_code == 201, (first_upload.status_code, first_upload.text)
    assert first_upload.json()["indexing_status"] == "pending"
    assert client.get(f"/jobs/{first_upload.json()['indexing_job_id']}", headers={"Authorization": f"Bearer {second_token}"}).json()["status"] == "pending"
    assert client.get(f"/jobs/{first_upload.json()['indexing_job_id']}", headers=other_headers).status_code == 404
    second_upload = client.post("/documents/upload", headers={"Authorization": f"Bearer {second_token}"}, files={"file": ("notes.txt", b"Second isolated note", "text/plain")})
    assert second_upload.status_code == 201, (second_upload.status_code, second_upload.text)
    assert first_upload.json()["document_id"] != second_upload.json()["document_id"]
    originals = list((Path("backend/storage") / account.json()["workspace_id"]).glob("*.bin"))
    assert {path.read_bytes() for path in originals} == {b"First isolated note", b"Second isolated note"}
    assert len(client.get("/documents", headers={"Authorization": f"Bearer {second_token}"}).json()) == 2
    assert client.get("/documents", headers=other_headers).json() == []
    assert client.get(f"/documents/{first_upload.json()['document_id']}", headers=other_headers).status_code == 403
    assert client.post("/documents/upload", headers={"Authorization": f"Bearer {second_token}"}, files={"file": ("../escape.txt", b"bad", "text/plain")}).status_code == 422
    assert client.post("/documents/upload", headers={"Authorization": f"Bearer {second_token}"}, files={"file": ("bad.pdf", b"not a pdf", "application/pdf")}).status_code == 415
    assert client.post("/documents/upload", headers={"Authorization": f"Bearer {second_token}"}, files={"file": ("broken.pdf", b"%PDF-not valid", "application/pdf")}).status_code == 400
    assert len(list((Path("backend/storage") / account.json()["workspace_id"]).glob("*.bin"))) == 2
    for path in ("/api/stats", "/api/graph"):
        assert client.get(path).status_code == 401
        assert client.get(path, headers={"Authorization": f"Bearer {second_token}"}).status_code == 503
    assert client.post("/api/ask", json={"query": "What is private?", "tenant_id": other_workspace}).status_code == 401
    assert client.post("/api/ask", json={"query": "What is private?", "tenant_id": other_workspace}, headers={"Authorization": f"Bearer {second_token}"}).status_code == 503
    assert client.post("/connectors/google_drive/sync", json={"config": {}}, headers={"Authorization": f"Bearer {second_token}"}).status_code == 503

print("Registration, login, identity, revocation, and duplicate-email checks passed against the isolated API.")

