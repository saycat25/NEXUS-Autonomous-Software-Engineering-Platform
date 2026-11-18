# NEXUS Implementation Plan

## Phase 0 — Foundation
- [x] Define local-first deployment and architecture boundaries.
- [x] Create Python package, configuration and FastAPI health endpoint.
- [x] Isolate DeepSeek API access behind a provider adapter.
- [x] Add local PostgreSQL, Redis and MinIO services.
- [ ] Add SQLAlchemy models, migrations and repository abstractions.
- [ ] Add authentication/authorization for local multi-user development.
- [ ] Add Temporal client, worker process and first durable workflow.
- [ ] Add structured logs, trace IDs and OpenTelemetry instrumentation.

**Exit criteria:** clean local setup from README; API and dependencies start; migrations run; Temporal workflow survives worker restart; tests run in CI.

## Phase 1 — Repository Intelligence
- [x] Implement workspace-bounded, read-only Python repository scanner.
- [x] Extract Python classes, functions and imports with AST.
- [ ] Add Tree-sitter parsers and language detection.
- [ ] Index call references, tests and configuration.
- [ ] Persist repository snapshots and symbols in PostgreSQL.
- [ ] Add lexical search and symbol lookup.
- [ ] Add vector retrieval after measuring lexical/symbol search quality.
- [ ] Add incremental indexing based on Git diffs and content hashes.

**Exit criteria:** ingest a real Python repository; return stable file/symbol inventory; update only changed files; never execute imported repository code; enforce workspace boundaries.

## Phase 2 — Engineering Brain
- [ ] Define task, requirement, design decision, plan and acceptance-criteria schemas.
- [ ] Build Architect and Planner capabilities.
- [ ] Add structured model outputs and schema-repair policy.
- [ ] Add task token/cost/time budgets.
- [ ] Add plan critique and risk classification.

**Exit criteria:** a natural-language engineering task produces a versioned, dependency-aware plan with acceptance criteria and risk flags.

## Phase 3 — Controlled Execution
- [ ] Implement Tool Broker with typed contracts and policy checks.
- [ ] Implement Git worktree creation and cleanup.
- [ ] Add disposable sandbox workers.
- [ ] Add command allowlists, timeouts, CPU/memory/PID limits and network-deny default.
- [ ] Record tool inputs, outputs, exit codes and artifact hashes.

**Exit criteria:** bounded tool plan modifies only its task worktree and produces a reproducible diff without host-secret access.

## Phase 4 — Multi-agent Engineering
- [ ] Add developer, QA, security and reviewer roles.
- [ ] Add task DAG scheduling and conflict detection.
- [ ] Add independent review context and test evidence.
- [ ] Add bounded repair loop with maximum attempts and escalation.

## Phase 5 — Delivery and production hardening
- [ ] GitHub App, branch protection and PR workflow.
- [ ] Human approval gates and audit export.
- [ ] Evaluation benchmark suite.
- [ ] Tenant isolation, backups, rate limits and abuse controls.
- [ ] Deployment and worker autoscaling strategy.

## First benchmark suite

Use small, deterministic Python repositories with seeded defects. Measure task success, regression rate, tests passed, repair success, human intervention, time and DeepSeek cost. Do not rely on agent self-evaluation as the primary success metric.
