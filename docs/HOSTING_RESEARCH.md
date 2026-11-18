# Hosting Evaluation — 17 November 2026

The immediate decision is **local-first**, not cloud-first. The workstation runs the API, local dependencies, Temporal development server and (later) sandbox workers. A cloud host is optional for an external demo/control plane.

A full always-on NEXUS deployment needs more than basic static web hosting: API, durable workflow orchestration, PostgreSQL, workers, repository indexing, artifact storage, logs and isolated code-execution environments. CPU/RAM requirements depend heavily on repository size and concurrency. LLM inference is remote through DeepSeek, so a GPU is not required for the initial system.

A practical small single-node target is 4 vCPU and 8–16 GB RAM with SSD storage and persistent volumes. This is an early multi-service sizing target, not a vendor minimum or production capacity guarantee. Oracle's free VM is smaller at 2 OCPUs / 12 GB RAM and should be treated as a constrained development host. Keep untrusted sandbox execution local or on a separate host.

## Shortlist

| Provider | Free / reference plan | Fit |
|---|---|---|
| Oracle Cloud Always Free | Up to 2 Ampere A1 OCPUs, 12 GB RAM, 200 GB block volume, 20 GB Object Storage | Best free VM candidate for API/control plane and light workers. ARM compatibility and regional capacity need checking. Keep untrusted sandbox execution separate. |
| Hetzner Cloud CAX21 | Published reference about $12.49/month, 4 ARM vCPUs, 8 GB RAM before tax; SKU availability must be checked | Attractive on paper, but don't plan around this SKU until it is orderable. |
| Contabo Cloud VPS Plus 4 | Published reference $13/month on a 24-month term, 4 AMD vCPUs, 8 GB RAM, 150 GB NVMe | x86 alternative; verify term, setup fees, region and final checkout price. |
| Render Free | 512 MB service; sleeps after 15 minutes idle | Temporary API/demo only, not durable workflows or workers. |
| Koyeb Free | 512 MB, 0.1 vCPU, 2 GB SSD; free instance cannot be a Worker Service | Not suitable for NEXUS workers. |
| Railway Free | $5 one-time trial credit for 30 days; then $1/month free credit | Brief deployment experiments only. |
| Neon Free | 1 GB storage/project and 100 CU-hours/month | Auxiliary metadata prototype only; not the only workflow persistence layer. |
| Upstash Redis Free | 256 MB, 500k commands/month, 10 GB bandwidth | Optional cache/prototype only; Redis is not workflow source of truth. |
| Supabase Free | 500 MB database; pauses after one week inactivity | App prototypes, not preferred for Temporal persistence. |

## Recommendation

1. Start with local Docker Compose for PostgreSQL, Redis and MinIO. Use Temporal CLI's local development server while building workflows.
2. Keep repository scanning and code execution on the user's local machine initially.
3. If a public demo is needed, try Oracle Always Free in the tenancy's home region, deploying only the control plane and light services. Confirm Ampere capacity before investing time in setup.
4. When the system needs more reliable continuous compute, compare a 4-vCPU / 8–16-GB VPS and verify region/network, backups, persistent disks, pricing term and IPv4 charges. Hetzner CAX21 and Contabo VPS Plus 4 are candidates, not purchases made by this project.
5. Never put untrusted-code sandboxing on the same host as the production control plane, database or secrets. Use separate workers with stronger isolation once leaving local development.

## Official vendor references

- Oracle Always Free resources: https://docs.oracle.com/pt-br/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm
- Oracle Brazil Free Tier: https://www.oracle.com/br/cloud/free/
- Hetzner June 2026 pricing adjustment: https://docs.hetzner.com/general/infrastructure-and-availability/price-adjustment/
- Hetzner cloud locations: https://docs.hetzner.com/cloud/general/locations/
- Contabo pricing: https://contabo.com/en/pricing/
- Render free plan: https://render.com/docs/free
- Koyeb instances: https://www.koyeb.com/docs/reference/instances
- Railway pricing: https://railway.com/pricing
- Neon free limits: https://github.com/neondatabase/website/blob/main/content/faqs/free-plan-limits-and-quotas.md
- Upstash Redis pricing: https://upstash.com/pricing/redis
- Supabase pricing: https://supabase.com/pricing
- Temporal self-hosting: https://docs.temporal.io/self-hosted-guide
