"""Bounded, authorized pagination smoke against the disposable local API."""

from secrets import token_urlsafe
from uuid import uuid4

import httpx
import time


def register(client: httpx.Client, suffix: str) -> dict:
    response = client.post("/auth/register", json={
        "email": f"pagination-{suffix}@example.com",
        "password": token_urlsafe(24),
        "workspace_name": f"Pagination fixture {suffix}",
    })
    assert response.status_code == 201, (response.status_code, response.text)
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def main() -> None:
    suffix = uuid4().hex
    with httpx.Client(base_url="http://127.0.0.1:18002", timeout=60) as client:
        for _ in range(30):
            try:
                if client.get("/ready").status_code == 200:
                    break
            except httpx.HTTPError:
                pass
            time.sleep(1)
        else:
            raise AssertionError("Isolated API did not become ready")
        owner = register(client, suffix)
        outsider = register(client, f"other-{suffix}")
        document_ids = []
        conversation_ids = []
        try:
            for number in range(27):
                response = client.post("/documents/upload", headers=owner, files={
                    "file": (f"page-{number:02}.txt", f"Synthetic pagination passage {number}.".encode(), "text/plain"),
                })
                assert response.status_code == 201, (number, response.status_code, response.text)
                document_ids.append(response.json()["document_id"])
            for number in range(51):
                response = client.post("/api/conversations", headers=owner, json={"title": f"Inquiry {number:02}"})
                assert response.status_code == 201, (number, response.status_code, response.text)
                conversation_ids.append(response.json()["id"])

            documents_first = client.get("/documents?skip=0&limit=25", headers=owner).json()
            documents_second = client.get("/documents?skip=25&limit=26", headers=owner).json()
            assert len(documents_first) == 25 and len(documents_second) == 2
            assert {item["id"] for item in documents_first}.isdisjoint(item["id"] for item in documents_second)
            assert {item["id"] for item in documents_first + documents_second} == set(document_ids)
            assert client.get("/documents?skip=0&limit=25", headers=outsider).json() == []

            conversations_first = client.get("/api/conversations?offset=0&limit=50", headers=owner).json()
            conversations_second = client.get("/api/conversations?offset=50&limit=51", headers=owner).json()
            assert len(conversations_first) == 50 and len(conversations_second) == 1
            assert {item["id"] for item in conversations_first}.isdisjoint(item["id"] for item in conversations_second)
            assert {item["id"] for item in conversations_first + conversations_second} == set(conversation_ids)
            assert client.get("/api/conversations?offset=0&limit=50", headers=outsider).json() == []
            assert client.get("/api/conversations?offset=10001&limit=50", headers=owner).status_code == 200
            print("27 documents and 51 conversations paged completely; second workspace saw none.")
        finally:
            for document_id in document_ids:
                client.delete(f"/documents/{document_id}", headers=owner)
            for conversation_id in conversation_ids:
                client.delete(f"/api/conversations/{conversation_id}", headers=owner)


if __name__ == "__main__":
    main()
