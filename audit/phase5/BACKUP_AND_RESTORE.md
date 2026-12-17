# Isolated cold backup and restoration drill

## Scope and safety

`backend/backup-local.ps1` stops the fixed `codesmiths-phase4-local` Compose project, archives its five named volumes, writes SHA-256 checksums, and restarts the project. It refuses to overwrite a destination. The archives cover PostgreSQL, uploaded files and model cache, Qdrant, Neo4j, and Redis. Redis is included for a complete local snapshot even though jobs and sessions are stored in PostgreSQL.

`backend/restore-local.ps1` checks every archive before creating fresh `codesmiths-phase5-restore_*` volumes. It refuses to overwrite existing restore volumes. `backend/compose.restore.yml` publishes no host ports. These scripts operate only on the named isolated local projects. They do not provide online, incremental, encrypted, or offsite production backups.

The ignored root `.env` is **not** copied into an archive. A real deployment must preserve its required secrets and configuration in a separate, access-controlled secret store. The restore drill used the same local `.env`; rotating `SECRET_KEY` would invalidate existing browser sessions.

## Reproduce on Windows

From the repository root, with the isolated stack running and no real organizational data:

```powershell
powershell -NoProfile -File backend/backup-local.ps1 -Destination backend/.local-backups/drill-unique-name
powershell -NoProfile -File backend/restore-local.ps1 -Source backend/.local-backups/drill-unique-name
docker compose -p codesmiths-phase5-restore --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.restore.yml up -d --wait postgres redis qdrant neo4j
Get-Content audit/phase5/tests/restore_probe.py -Raw | docker compose -p codesmiths-phase5-restore --env-file .env -f backend/compose.phase4.yml -f backend/compose.phase4.runtime.yml -f backend/compose.restore.yml run -T --rm --no-deps api python -
```

Run the last probe against the original project by omitting `-p codesmiths-phase5-restore` and `-f backend/compose.restore.yml`; compare the JSON. The probe checks document permission tenant ownership, every stored vector's document and chunk provenance, a tenant-filtered vector query, every graph relationship's stored passage quote, and a SHA-256 fingerprint of uploaded files. It does not emit document text or credentials. After inspection, `docker compose -p codesmiths-phase5-restore ... stop` stops the disposable restore services without deleting their volumes.

## Observed drill, 4 December 2026

- A cold backup of the isolated synthetic stack completed and the original services returned healthy. The archive manifest and five SHA-256 checksums were written to an ignored local directory.
- Restoration into five fresh volumes completed. PostgreSQL, Redis, Qdrant, and Neo4j became healthy with no published ports.
- Original and restored probes both reported: 107 documents, 118 versions, 118 chunks, 107 permissions, 101 stored files, 94 vector points, 214 graph nodes, and 63 graph relationships. The stored-file fingerprint matched: `e347c89f547cceeef1dc88dc357b351282e85992034b8ec68f182781508969a5`.
- Both probes passed one tenant-filtered vector query and validated vector and graph provenance against stored chunks. No cross-tenant permission mismatch was found.
- Observed component times were approximately 80–90 seconds for the cold backup and restart, 35 seconds for archive extraction, and 12 seconds for restored data-service readiness. The first restored probe required an additional cold API image build of roughly 2–3 minutes. These are local observations, not availability guarantees.

The cold snapshot has no write gap **while services are stopped**. Writes committed after the snapshot would be lost if restored from it. A production recovery point target, recovery time target, backup retention period, encryption policy, and offsite copy have not been established. A full browser journey against the restored API has not yet been run; this drill verifies recoverable data stores and provenance, not public deployment readiness.

## Staging release-candidate drill, 17 December 2026

The same guarded scripts now accept `-Staging`, restricting the source to `codesmiths-phase5-staging` and archiving all seven volumes, including Caddy certificate/configuration state. The ignored local backup at `backend/.local-backups/staging-20261217-rc` was checksum-verified and restored into fresh `codesmiths-phase5-staging-restore_*` volumes. The unpublished restore overlay started all services healthy. The original and restored provenance probes matched exactly: 11 documents, 11 versions, 11 chunks, 11 permissions, 10 vector points, 10 graph nodes, seven relationships, one tenant-filtered search check and the same uploaded-file SHA-256 fingerprint. A rollback rehearsal stopped the disposable stack, restarted the untouched original stack, repeated the matching probe and returned trusted HTTPS readiness 200. No volumes were deleted or overwritten.

Reproduce only with synthetic data: run `backup-local.ps1 -Destination <new ignored directory> -Staging`, `restore-local.ps1 -Source <that directory> -Staging`, then start the restore project with the base, runtime, staging and `compose.staging-restore.yml` overlays using `-p codesmiths-phase5-staging-restore`. Stop the original project first to stay within local memory limits. The restore overlay publishes no ports. Secrets remain separate from the archive; the same ignored staging secret files were supplied to both copies. This is a cold, single-host drill with no measured RPO/RTO, encryption, offsite copy or restored browser journey.
