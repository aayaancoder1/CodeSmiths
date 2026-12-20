# Isolated HTTPS staging configuration

**20 December closure:** Local CA trust, authenticated browser access, clean locked backend build, cold restoration and rollback are verified; see `FRONTEND_VERIFICATION.md` and `STAGING_OUTAGE_MATRIX.md`. The frontend now rebuilds Caddy with patched, locked Go dependencies; the exact final image and a fresh backend build passed mandatory hosted fixable-high scans. See `FRONTEND_RUNTIME_SECURITY.md`. This remains a local synthetic staging configuration, not a public deployment guide for real data. See `KNOWN_LIMITATIONS.md` for the remaining hosting dependencies.

Updated 16 December 2026. `backend/compose.staging.yml` is a disposable local staging overlay for synthetic data. It is **not** authorization or a complete configuration for public production deployment.

## Layout and controls

The overlay creates a separate `codesmiths-phase5-staging` project with fresh named volumes. PostgreSQL, Redis, Qdrant, Neo4j, the API and worker publish no host ports. A dedicated internal network carries data-service traffic; the Caddy frontend reaches only the API on an edge network. The worker has a separate egress network for model downloads. The only published port is `127.0.0.1:18443` for HTTPS. Caddy serves the built frontend and strips `/api/backend` before forwarding to the API. Its `tls internal` certificate is for local validation only and is not publicly trusted.

The API runs with production-mode configuration and a secure session cookie. Containers retain the existing read-only API/worker roots, dropped capabilities and named data volumes. The overlay adds CPU/memory ceilings and restart policies. Database migration must complete before API/worker startup. The frontend build uses digest-pinned Node 22, Go 1.27.5 and Caddy 2.11.9 images. Locked Go modules build the patched Caddy binary; available Alpine packages are upgraded before the final-image scan. Root `.dockerignore` limits its build context to frontend assets, the Go module lock files and Caddy configuration; it excludes `.env`, audit artifacts and backend data.

## Reproduce with synthetic data

Use the ignored root `.env` generated for local testing. The staging project uses its random local credentials but new volumes. From the repository root:

```powershell
node backend/create-staging-secrets.mjs
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml config --quiet
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml up -d --build --wait
docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml ps
```

The generator creates ignored, non-overwritten local files for the API signing key, operator metrics token and optional Gemini test key. The staging API reads the signing key from a Compose-mounted file; the worker and migration process receive the same file. The API reads the metrics token and optional Gemini key from mounted files. To supply a bounded test key, enter it directly into `.local-staging/GEMINI_API_KEY` from a trusted local terminal, then recreate only the staging API. Never print or commit the key. The database, Redis and Neo4j passwords still come from the ignored synthetic `.env`; this is **partial** file-based injection, not a production secret-store integration.

For an isolated command-line HTTPS smoke, use the local CA bypass only against this disposable test endpoint: `curl.exe --insecure --resolve codesmiths.test:18443:127.0.0.1 https://codesmiths.test:18443/api/backend/ready`. A browser requires the staging CA to be trusted and the test hostname mapped locally. Never use `--insecure` for real organizational data.

Preserve named volumes when stopping: `docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.staging.yml stop`. Do not use `down -v` on data you intend to retain.

## Observed validation

Compose configuration inspection showed only frontend port 18443 published to loopback and no host ports for the API or data stores. The pinned frontend image built successfully and Caddy validated its configuration. A separate staging project started with healthy PostgreSQL, Redis and API. Through HTTPS, the frontend, API `/health` and `/ready` returned 200. A synthetic account registered through the proxy (201), uploaded a small TXT document (201), and its indexing job completed. Its test session was logged out (204). The cookie had `HttpOnly`, `SameSite=Strict` and `Secure` flags. One temporary tool output accidentally included this synthetic cookie before it was immediately revoked; no real data or production credential was involved.

The first locked backend image rebuild timed out while `uv sync` downloaded a wheel. The initial topology test therefore used a temporary local image built from an existing verified image; that first smoke was not a reproducible release-artifact test. Host loopback forwarding on this Docker Desktop session was unavailable, so HTTPS was exercised from inside the frontend container with the expected hostname and the local CA bypass.

On 17 December, a clean locked backend image build completed locally from `backend/Dockerfile.phase4`, and the staging stack was recreated with freshly built API, worker and migration images. All services became healthy. The API loaded the mounted signing key while `SECRET_KEY`, `OPS_METRICS_TOKEN` and `GEMINI_API_KEY` were absent from its configured environment. The mounted metrics token returned 200; a wrong token returned 403. The HTTPS home and readiness routes returned 200 from inside Caddy. The current staging certificate was bypassed for these command-line checks and is still not publicly trusted.

## Release requirements still open

The trusted staging browser check exposed a port mismatch in the initial overlay: Caddy listened on 8443 inside the network while `FRONTEND_ORIGIN` specified 18443. Authentication writes from an internal browser therefore returned 403. Caddy and the container port now use 18443 consistently. A rerun registered a synthetic account, uploaded and indexed a TXT file, opened the workspace graph, switched both curated themes, checked 1440/768/390/320 px for page overflow, and logged out successfully. The actual screenshots are `screenshots/staging-{light,dark}-{1440,768,390,320}.png`. The browser ran on the isolated edge network with the local CA installed in Chromium's NSS trust store and Node's CA setting; no TLS error bypass was used. Separately, `curl --cacert` returned home and readiness 200 with certificate verification result 0. This is **local CA trust**, not a publicly trusted certificate.

The isolated API outage drill returned HTTPS 502 while the API was stopped and 200 from `/ready` after it restarted. A cold backup of all seven staging volumes completed into the ignored `backend/.local-backups/staging-20261217-rc` directory. Checksums passed, and restoration into fresh unpublished `codesmiths-phase5-staging-restore_*` volumes completed without overwriting the original. The restored stack became healthy. The original and restored probes matched exactly: 11 documents, 11 versions, 11 chunks, 11 permissions, 10 vector points, 10 graph nodes, seven relationships, one tenant-filtered search check and a matching stored-file SHA-256 fingerprint. The disposable stack was stopped, the original stack restarted, and its fingerprint still matched. Trusted HTTPS `/ready` returned 200 with TLS verification result 0 after rollback. The backup and probe JSON remain in the ignored local backup directory. This validates cold recovery of this small synthetic snapshot, not online backup or a production RPO/RTO.

- Replace the staging internal CA with a trusted public certificate and validate DNS, proxy headers and access controls for an approved deployment target.
- Inject database, Redis and Neo4j credentials from a protected store or approved deployment secret mechanism. Application signing, model and monitoring secrets are file-mounted for isolated staging, but local files and synthetic `.env` do not meet production secret-management requirements.
- Rebuild both runtime images for each proposed release and require the hosted fixable-high gates. Use `docker build --no-cache -t codesmiths-backend:rc -f backend/Dockerfile.phase4 backend` when verifying a local backend image after a new OS advisory; a cached `apt-get upgrade` layer retained vulnerable packages on 20 December. The cold staging migration/rollback and restore drill is recorded, but production recovery still needs target-specific validation.
- Configure protected monitoring access, alert delivery, retention, storage encryption, host firewalling and offsite backups. Set and rehearse RPO/RTO and recovery ownership.
- Size CPU and memory using representative load. The configured container ceilings total more than 9 GiB, but no peak whole-stack profile or production cost estimate has been established.

Do not use this configuration for real organizational data or public deployment.
