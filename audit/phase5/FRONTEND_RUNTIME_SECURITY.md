# Frontend runtime image remediation

20 December 2026. Scans used the pinned Grype image from `.github/workflows/verify.yml`, a socket-free Docker archive of the actual runtime image, and `--fail-on high --only-fixed`. The old pinned `caddy:2.11.9-alpine` image failed with **41 fixable high matches**; several are duplicate matches for related Alpine packages. No critical match was observed.

| Affected package in old image | Installed version | Fix applied |
| --- | --- | --- |
| Go standard library | 1.27.3 | Rebuilt binary with pinned Go 1.27.5; four high scanner matches required 1.27.5 |
| `golang.org/x/net` | 0.60.0 | Pinned 0.64.0; two high matches required 0.62.0 or 0.64.0 |
| `github.com/klauspost/compress` | 1.20.1 | Pinned 1.20.2; one high match |
| BusyBox, `busybox-binsh`, `ssl_client` | 1.37.0-r31 | Alpine package upgrade; fixes through r35 |
| `libcrypto3`, `libssl3` | 3.5.9-r0 | Alpine package upgrade; fixes through 3.5.10-r0 |
| zlib | 1.3.2-r1 | Alpine package upgrade to available 1.4-r0 |

The official Caddy release remained 2.11.9 when checked, so upgrading only the official image would retain the Go findings. `backend/caddy-build/go.mod` and `go.sum` pin the source module and dependency hashes. The builder and official runtime base use exact image digests. The final image identifies its downstream build as `v2.11.9-codesmiths.1`. Its unchanged Caddyfile validated; staging retained read-only root, dropped capabilities, `no-new-privileges`, private network and local HTTPS configuration.

The exact final image passed the local gate with **zero fixable high or critical findings**. The same image build and gate passed hosted PR #53's `staging-config` job. Four fixable medium findings remain in OpenTelemetry packages (`otel`, `otel/trace`, `otel/sdk`, `otel/sdk/log`); they are below the existing threshold and should be reviewed when Caddy updates its dependency graph. The earlier unpatched image supplied the negative control: the same policy exited nonzero on its high findings. Scanner results are dated; future builds must continue to pass the hosted gate.

A stored, older local backend staging image later failed the same gate on Debian `login`/`passwd` high findings (CVE-2026-150246). A rebuild that reused the cached OS-upgrade layer also failed. A no-cache build installed Debian's fixed `1:4.13.1+dfsg1-0+deb12u1` packages and passed the local gate; PR #53's fresh hosted backend build passed too. The API and worker were replaced with that exact clean-scanned image. Rebuild without stale OS package layers before using a local image as a release candidate.
