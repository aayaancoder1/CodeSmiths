# Isolated runtime container hardening

Verified 7 December 2026 against the local synthetic-data Compose stack. The API and indexing worker now use read-only root filesystems, a bounded temporary filesystem, dropped Linux capabilities, `no-new-privileges`, and a 256-process limit. Model caches and source files have explicit writable and read-only mounts respectively.

`docker compose --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml config --quiet` passed. `up -d --wait api worker` reported both services healthy. `docker inspect` confirmed `ReadonlyRootfs=true`, `CapDrop=["ALL"]`, and `no-new-privileges:true` on both containers. Synthetic PDF and DOCX upload, indexing, preview, search, and tenant-isolation checks passed after restart, each indexing in about 2.03 seconds in this local run.

This is a local development stack, not a production deployment manifest. Containers still run as root; the existing persistent `/data` volume needs an ownership migration before a non-root runtime can be adopted. Production network isolation, TLS, secret delivery, image scanning, storage encryption, resource sizing, and rollback remain open.
