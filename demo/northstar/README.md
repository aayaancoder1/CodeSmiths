# Northstar Operations synthetic dossier

This fictional four-document incident dossier exercises real upload, asynchronous indexing, source search, extracted graph relationships, citation inspection and workspace isolation. The static, account-free application tour remains illustrative; it does not upload these files or generate live answers.

## Run in isolated staging

Start the local staging stack as described in [`audit/phase5/DEPLOYMENT_GUIDE.md`](../../audit/phase5/DEPLOYMENT_GUIDE.md). From the repository root in PowerShell, the following command runs the default model-free check. It mounts only the fictional files, test script, Playwright dependencies and local test CA. It requires the existing `mcr.microsoft.com/playwright:v1.65.1-noble` image and does not disable certificate verification.

```powershell
$edgeIp = docker inspect codesmiths-phase5-staging-frontend-1 --format '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}'
docker run --rm --network codesmiths-phase5-staging_edge --add-host "codesmiths.test:$edgeIp" `
  -v "${PWD}/demo/northstar/verify-staging.mjs:/app/verify-staging.mjs:ro" `
  -v "${PWD}/demo/northstar:/demo:ro" `
  -v "${PWD}/node_modules:/app/node_modules:ro" `
  -v "${PWD}/.local-staging/staging-root.crt:/ca/root.crt:ro" `
  -e NODE_EXTRA_CA_CERTS=/ca/root.crt --entrypoint bash mcr.microsoft.com/playwright:v1.65.1-noble `
  -lc 'apt-get update -qq && apt-get install -y -qq libnss3-tools >/dev/null && mkdir -p /root/.pki/nssdb && certutil -N -d sql:/root/.pki/nssdb --empty-password && certutil -A -d sql:/root/.pki/nssdb -n codesmiths-staging -t "C,," -i /ca/root.crt && node /app/verify-staging.mjs'
```

The script creates two random, disposable synthetic workspaces and never prints their credentials. It uploads the four `.txt` documents, waits for indexing, checks search and graph results, and confirms the second workspace cannot retrieve the first workspace's sources. To make one optional live answer request, add `-e DEMO_VERIFY_ANSWER=1` before `--entrypoint` when the isolated API already has an authorized test Gemini key. The key stays in the API container; it is not passed to the browser check.

For a manual presentation, create a fresh local workspace, upload the files in filename order, wait for all indexing jobs to read **completed**, then follow [`QUESTIONS.md`](QUESTIONS.md). Show the source inspector and graph after asking. For the missing revenue and task-assignment questions, judge the actual response against the documents; do not present an invented answer as a capability. Finish by opening a separate empty workspace to demonstrate isolation.

The local CA is not publicly trusted. This dossier and script do not constitute a public deployment or an enterprise security assessment. Keep the workspaces synthetic and isolated.
