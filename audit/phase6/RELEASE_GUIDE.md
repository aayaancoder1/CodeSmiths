# Release candidate scope and deployment decision

The current target is an access-controlled portfolio demonstration with fictional data. The release candidate can be verified locally; this guide does **not** authorize a public endpoint, paid service or real organizational document. `audit/phase5/DEPLOYMENT_GUIDE.md` is the tested isolated staging procedure.

## Supported configurations

| Configuration | Current evidence | Decision |
| --- | --- | --- |
| Local development | Reproducible locked dependencies and Compose; backend and frontend tests. | Supported for fictional data. |
| Isolated staging | Loopback HTTPS with locally trusted CA, private services, image scans, browser journey and cold restore drill. | Supported for controlled verification. |
| Restricted hosted synthetic demo | Architecture can be adapted, but no approved host, domain, public TLS, secret store or target-specific restore/alert delivery is configured. | Plan only; do not expose until approved and verified. |
| Public demo or real-data production | No public-target security and recovery validation. | Not ready. |

The single-host Compose topology is the smallest plausible hosted adaptation, but it creates one failure domain and needs a public TLS certificate, firewall, private database ports, protected secrets, encrypted persistent volumes, scheduled offsite backups, alert delivery and documented owner response. A more durable deployment would separate the proxy/API/worker from managed PostgreSQL and other data services, but it requires compatibility, cost and restore testing that has not occurred. No cloud configuration in this repository has been exercised as a real deployment.

## Resource and cost planning, not a purchase recommendation

The isolated Compose memory ceilings sum to more than 9 GiB, with the worker allowed 4 GiB. One local 178.9 KB distinct-text document took 32.58 seconds and a worker point sample during a repeated-text run reached 3.938 GiB. A hypothetical 16 GiB, eight-vCPU shared VM has headroom above the configured ceilings, but the project has no measured whole-stack peak or sustained-user capacity. The official [DigitalOcean Basic Droplet table](https://www.digitalocean.com/pricing/droplets) listed a 16 GiB/eight-vCPU plan at **US$96/month** when checked on 21 December 2026. Its [weekly VM backup plan](https://docs.digitalocean.com/products/backups/details/pricing/) adds 20%, about **US$19.20/month**, for an illustrative **US$115.20/month** compute-and-VM-backup subtotal. An optional [Spaces object-storage subscription](https://www.digitalocean.com/pricing/spaces-object-storage) starts at **US$5/month**; the app has no configured offsite backup export to it, so that line is only a planning allowance.

These are current list prices, not a quote or complete bill. They exclude domain, public IPv4 where charged, tax, transfer overages, managed secrets, monitoring, offsite database backups, support and Gemini usage. The actual Gemini 2.5 Flash bill depends on input and output tokens, thinking-token rules, billing tier and traffic; use the [official model pricing page](https://ai.google.dev/gemini-api/docs/pricing) and a capped request budget before approval. The Phase 5 seven-call sample reported 898 prompt and 568 output tokens, which is far too small to forecast monthly usage. Compare a provider-specific design only after expected sessions, storage, document sizes and recovery targets are defined.

## Release gate for a future approved target

1. Select the host, domain, access policy, budget cap and data classification. Keep the demonstration synthetic.
2. Configure public-trust TLS, private service networking, host firewall and trusted proxy headers; verify the actual browser origin and cookies.
3. Inject signing, database, cache, graph, model and monitoring secrets through an approved protected mechanism. Rotate test secrets before exposure.
4. Build both images from locked inputs and require the existing fixable-high vulnerability gates, secret checks and hosted tests against the exact release commit.
5. Set encrypted storage, scheduled independent backups, retention, restore ownership, RPO/RTO and alert delivery; rehearse recovery on the chosen target.
6. Run authenticated upload/index/search/answer/citation/graph/history/logout and tenant-isolation journeys through that target. Check both themes, keyboard interaction and responsive widths.
7. Review unsupported recovery, connector and model-quality limits with the intended audience. Approve exposure separately; merge alone is not deployment permission.

The current local CA, cold seven-volume restore and six hosted jobs are useful evidence for development. They cannot substitute for target-specific verification.
