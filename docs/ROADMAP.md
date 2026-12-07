# NEXUS engineering roadmap

## Milestone 0.1 — Local foundation (current)
- FastAPI health, workspace listing and repository scan endpoints.
- Responsive local dashboard for selecting a workspace and viewing scan results.
- CLI commands: `nexus doctor`, `nexus workspaces` and `nexus scan`.
- Workspace-bounded, read-only Python scanner.
- AST symbols, parent relationships and import metadata.
- Central DeepSeek adapter with text and schema-validated JSON operations.
- Local PostgreSQL, Redis and MinIO development services.
- CI for Python lint, tests, static typing and JavaScript syntax.

## Milestone 0.2 — Repository intelligence
- Tree-sitter parsers and language adapters.
- Persistent repository snapshots and symbol records.
- Import/call dependency graph.
- Hybrid retrieval (lexical, symbol and embedding search).
- Incremental indexing based on Git diff.

## Milestone 0.3 — Engineering brain
- Typed task, requirement, plan and acceptance-criteria contracts.
- Architect and planner agents.
- Model routing, token/cost budgets and structured telemetry.
- Evaluation fixtures and deterministic grading.

## Milestone 0.4 — Controlled execution
- Temporal workflows and durable activities.
- Tool broker with strict schemas and policy checks.
- Git worktrees and patch validation.
- Disposable isolated execution workers.

## Milestone 0.5 — Multi-agent engineering
- Developer, QA, security and independent reviewer roles.
- Dependency-aware parallel task execution.
- Bounded repair loops and checkpoint/recovery.

## Milestone 0.6 — Delivery integration
- GitHub App with least-privilege permissions.
- Branches, commits and draft pull requests.
- Human approval gates and complete audit trail.

## Milestone 1.0 — Production hardening
- Authentication, organizations and tenant isolation.
- Hardened sandbox and egress controls.
- Metrics, traces, logs, quotas and billing controls.
- Load, resilience, security and agent benchmark suites.
