# Isolated HTTPS staging configuration

Updated 16 December 2026. `backend/compose.staging.yml` is a disposable local staging overlay for synthetic data. It is **not** authorization or a complete configuration for public production deployment.

## Layout and controls

The overlay creates a separate `codesmiths-phase5-staging` project with fresh named volumes. PostgreSQL, Redis, Qdrant, Neo4j, the API and worker publish no host ports. A dedicated internal network carries data-service traffic; the Caddy frontend reaches only the API on an edge network. The worker has a separate egress network for model downloads. The only published port is `127.0.0.1:18443` for HTTPS. Caddy serves the built frontend and strips `/api/backend` before forwarding to the API. Its `tls internal` certificate is for local validation only and is not publicly trusted.

The API runs with production-mode configuration and a secure session cookie. Containers retain the existing read-only API/worker roots, dropped capabilities and named data volumes. The overlay adds CPU/memory ceilings and restart policies. Database migration must complete before API/worker startup. The frontend build uses digest-pinned Node 22 and Caddy 2.11.9 images. Root `.dockerignore` limits its build context to frontend assets and excludes `.env`, audit artifacts and backend data.

## Reproduce with synthetic data

Use the ignored root `.env` generated for local testing. The staging project uses its random local credentials but new volumes. From the repository root:

```powershell
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml config --quiet
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml up -d --build --wait
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml ps
```

For an isolated command-line HTTPS smoke, use the local CA bypass only against this disposable test endpoint: `curl.exe --insecure --resolve codesmiths.test:18443:127.0.0.1 https://codesmiths.test:18443/api/backend/ready`. A browser requires the staging CA to be trusted and the test hostname mapped locally. Never use `--insecure` for real organizational data.

Preserve named volumes when stopping: `docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml stop`. Do not use `down -v` on data you intend to retain.

## Observed validation

Compose configuration inspection showed only frontend port 18443 published to loopback and no host ports for the API or data stores. The pinned frontend image built successfully and Caddy validated its configuration. A separate staging project started with healthy PostgreSQL, Redis and API. Through HTTPS, the frontend, API `/health` and `/ready` returned 200. A synthetic account registered through the proxy (201), uploaded a small TXT document (201), and its indexing job completed. Its test session was logged out (204). The cookie had `HttpOnly`, `SameSite=Strict` and `Secure` flags. One temporary tool output accidentally included this synthetic cookie before it was immediately revoked; no real data or production credential was involved.

The locked backend image rebuild from a clean context could **not** be verified in this run: the package registry timed out while `uv sync` downloaded a wheel. To test the topology, a temporary local image was built from the existing verified local backend image with the current application source copied in; this is not a reproducible release artifact. The production Dockerfile was left unchanged. Host loopback forwarding on this Docker Desktop session was unavailable, so HTTPS was exercised from inside the frontend container with the expected hostname and the local CA bypass.

## Release requirements still open

- Replace the staging internal CA with a trusted public certificate and validate DNS, proxy headers and access controls for an approved deployment target.
- Inject database, Redis, Neo4j, signing, model and monitoring secrets from a protected store. This staging overlay still uses the ignored local `.env` for synthetic credentials; it does not meet production secret-management requirements.
- Validate clean backend image builds when package access is reliable; scan the final frontend and proxy image, then verify migration/rollback and backup/restore against staging volumes.
- Configure protected monitoring access, alert delivery, retention, storage encryption, host firewalling and offsite backups. Set and rehearse RPO/RTO and recovery ownership.
- Size CPU and memory using representative load. The configured container ceilings total more than 9 GiB, but no peak whole-stack profile or production cost estimate has been established.

Do not use this configuration for real organizational data or public deployment.
