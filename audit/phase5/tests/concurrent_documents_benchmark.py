"""Bounded synthetic API benchmark; only runs against the isolated loopback stack."""

import asyncio
import json
import statistics
import time
from secrets import token_urlsafe
from uuid import uuid4

import httpx

BASE_URL = "http://127.0.0.1:18002"
USERS = 8
REQUESTS_PER_USER = 12


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    return round(ordered[min(len(ordered) - 1, int(fraction * len(ordered)))], 1)


async def main() -> None:
    suffix = uuid4().hex
    async with httpx.AsyncClient(base_url=BASE_URL, timeout=15) as client:
        ready = await client.get("/ready")
        assert ready.status_code == 200, ready.text
        tokens = []
        for number in range(USERS):
            response = await client.post("/auth/register", json={
                "email": f"bench-{number}-{suffix}@example.com",
                "password": token_urlsafe(24),
                "workspace_name": f"Synthetic benchmark {number} {suffix}",
            })
            assert response.status_code == 201, (response.status_code, response.text)
            tokens.append(response.json()["access_token"])

        async def worker(token: str) -> tuple[list[float], list[int]]:
            elapsed, failures = [], []
            headers = {"Authorization": f"Bearer {token}"}
            for _ in range(REQUESTS_PER_USER):
                started = time.perf_counter()
                try:
                    response = await client.get("/documents", headers=headers, params={"limit": 20})
                    elapsed.append((time.perf_counter() - started) * 1000)
                    if response.status_code != 200 or response.json() != []:
                        failures.append(response.status_code)
                except httpx.HTTPError:
                    elapsed.append((time.perf_counter() - started) * 1000)
                    failures.append(0)
            return elapsed, failures

        started = time.perf_counter()
        results = await asyncio.gather(*(worker(token) for token in tokens))
        duration = time.perf_counter() - started
    latencies = [item for times, _ in results for item in times]
    failures = [item for _, errors in results for item in errors]
    assert len(latencies) == USERS * REQUESTS_PER_USER
    report = {
        "target": BASE_URL,
        "scenario": "authenticated empty document list, separate synthetic workspaces",
        "users": USERS,
        "requests": len(latencies),
        "failures": len(failures),
        "failure_statuses": failures,
        "elapsed_seconds": round(duration, 2),
        "throughput_requests_per_second": round(len(latencies) / duration, 1),
        "latency_ms": {"p50": percentile(latencies, .5), "p95": percentile(latencies, .95),
                       "max": round(max(latencies), 1), "mean": round(statistics.mean(latencies), 1)},
    }
    print(json.dumps(report, indent=2))
    assert not failures, "Benchmark returned unexpected or cross-workspace data"


if __name__ == "__main__":
    asyncio.run(main())
