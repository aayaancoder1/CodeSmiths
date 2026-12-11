"""Four isolated synthetic uploads and indexing jobs on the local stack."""

import asyncio
import json
import time
from secrets import token_urlsafe
from uuid import uuid4

import httpx

BASE_URL = "http://127.0.0.1:18002"
USERS = 4


async def main() -> None:
    suffix = uuid4().hex
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=60) as client:
        assert (await client.get("/ready")).status_code == 200
        tokens = []
        for number in range(USERS):
            response = await client.post("/auth/register", json={
                "email": f"index-bench-{number}-{suffix}@example.com",
                "password": token_urlsafe(24),
                "workspace_name": f"Index benchmark {number} {suffix}",
            })
            assert response.status_code == 201, (response.status_code, response.text)
            tokens.append(response.json()["access_token"])

        async def worker(number: int, token: str) -> dict:
            headers = {"Authorization": f"Bearer {token}"}
            content = (f"Synthetic indexing marker {number} {suffix}.\n" * 100).encode()
            document_id = None
            started = time.perf_counter()
            try:
                uploaded = await client.post("/documents/upload", headers=headers, files={
                    "file": (f"benchmark-{number}.txt", content, "text/plain"),
                })
                assert uploaded.status_code == 201, (uploaded.status_code, uploaded.text)
                document_id = uploaded.json()["document_id"]
                upload_seconds = round(time.perf_counter() - started, 2)
                job_id = uploaded.json()["indexing_job_id"]
                for _ in range(60):
                    job = await client.get(f"/jobs/{job_id}", headers=headers)
                    assert job.status_code == 200, (job.status_code, job.text)
                    status = job.json()["status"]
                    assert status != "failed", job.text
                    if status == "completed":
                        return {"upload_seconds": upload_seconds,
                                "index_seconds": round(time.perf_counter() - started, 2),
                                "bytes": len(content), "status": status}
                    await asyncio.sleep(2)
                raise AssertionError(f"Indexing timed out for job {job_id}")
            finally:
                if document_id:
                    deleted = await client.delete(f"/documents/{document_id}", headers=headers)
                    assert deleted.status_code == 200, (deleted.status_code, deleted.text)

        started = time.perf_counter()
        results = await asyncio.gather(*(worker(number, token) for number, token in enumerate(tokens)))
        print(json.dumps({"users": USERS, "wall_seconds": round(time.perf_counter() - started, 2),
                          "results": results}, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
