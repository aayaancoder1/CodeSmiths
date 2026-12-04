"""Exercise one-use membership invitation against the disposable local API."""

from secrets import token_urlsafe
from uuid import uuid4

import httpx

suffix = uuid4().hex
owner_email = f"owner-{suffix}@example.com"
member_email = f"member-{suffix}@example.com"
with httpx.Client(base_url="http://127.0.0.1:18002", timeout=30) as client:
    owner = client.post("/auth/register", json={"email": owner_email, "password": token_urlsafe(24), "workspace_name": f"Membership fixture {suffix}"})
    assert owner.status_code == 201, owner.text
    owner_headers = {"Authorization": f"Bearer {owner.json()['access_token']}"}
    invitation = client.post("/auth/invitations", headers=owner_headers, json={"email": member_email})
    assert invitation.status_code == 201, invitation.text
    code = invitation.json()["invitation_code"]
    assert len(code) >= 40
    assert client.post("/auth/accept-invitation", json={"email": f"wrong-{suffix}@example.com", "password": token_urlsafe(24), "invitation_code": code}).status_code == 400
    accepted = client.post("/auth/accept-invitation", json={"email": member_email, "password": token_urlsafe(24), "invitation_code": code})
    assert accepted.status_code == 201, accepted.text
    assert client.post("/auth/accept-invitation", json={"email": member_email, "password": token_urlsafe(24), "invitation_code": code}).status_code == 400
    member_headers = {"Authorization": f"Bearer {accepted.json()['access_token']}"}
    members = client.get("/auth/members", headers=owner_headers)
    assert members.status_code == 200 and {item["email"] for item in members.json()} == {owner_email, member_email}, members.text
    assert next(item for item in members.json() if item["email"] == owner_email)["is_owner"]
    assert not next(item for item in members.json() if item["email"] == member_email)["is_owner"]
    assert client.get("/auth/members", headers=member_headers).status_code == 403
    assert client.post("/auth/invitations", headers=member_headers, json={"email": f"third-{suffix}@example.com"}).status_code == 403
    assert client.get("/audit", headers=member_headers).status_code == 403
    member_profile = client.get("/auth/me", headers=member_headers).json()
    owner_profile = client.get("/auth/me", headers=owner_headers).json()
    assert member_profile["workspace_id"] == owner_profile["workspace_id"]
    assert member_profile["is_owner"] is False and owner_profile["is_owner"] is True
    duplicate = client.post("/auth/register", json={"email": member_email.upper(), "password": token_urlsafe(24), "workspace_name": f"Duplicate fixture {suffix}"})
    assert duplicate.status_code == 409, duplicate.text
    assert client.post("/auth/invitations", headers=owner_headers, json={"email": member_email}).status_code == 409
    print("PASS: owner-created one-use invitation, email binding, member login, owner-only management and audit")
