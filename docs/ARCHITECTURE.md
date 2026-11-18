# NEXUS Architecture — Initial Decisions

## Product boundary

NEXUS is an engineering automation platform. It analyzes repositories, plans changes, uses specialized agents, executes work in isolated workspaces, validates results and prepares changes for human review.

## Deployment decision: local-first

The developer workstation is the first control plane and execution environment. This avoids early hosting costs, keeps repository data local and allows the sandbox security model to be designed before exposing workers to the internet.

A later hosted control plane can dispatch jobs to registered local or cloud workers. This is an extension point, not a requirement for v0.1.

## Integration defaults

- Local Git repositories are supported first.
- GitHub App integration is the target remote integration; broad personal access tokens are not the default.
- Read and analyze automatically; modify only inside task workspaces; require approval for publishing or high-impact operations.
- Web dashboard and CLI are target interfaces. API and domain layers remain independent.

## Core subsystems

- API/control plane: FastAPI, authentication, project/task endpoints.
- Workflow orchestration: Temporal workflows and activities.
- Model gateway: DeepSeek adapter, model routing, token/cost budgets, structured output validation.
- Repository intelligence: scanners, AST/Tree-sitter, symbol index, dependency graph, lexical + vector retrieval.
- Tool broker: typed tool registry, permissions, path checks, timeouts and audit records.
- Sandbox workers: disposable isolated environments; no Docker host socket exposed to agents.
- Evaluation: task fixtures, tests, graders and regression benchmarks.
- Observability: traces, structured logs, metrics and per-task cost records.

## Technology choices

| Concern | Initial choice | Reason |
|---|---|---|
| API | FastAPI | Typed async Python API |
| Schemas | Pydantic v2 | Strong contracts at model/tool boundaries |
| Durable workflows | Temporal | Long-running tasks, retries, checkpoints and recovery |
| LLM | DeepSeek API | Requested model provider |
| Relational state | PostgreSQL | Tasks, projects, runs and approvals |
| Cache / ephemeral coordination | Redis | Cache and short-lived coordination; not workflow source of truth |
| Code parsing | Python AST + Tree-sitter | Structural code understanding |
| Git operations | Git CLI + worktrees | Reliable repository operations and isolated branches |
| Artifact store | MinIO locally; S3-compatible later | Patches, logs, test reports and bundles |
| Telemetry | OpenTelemetry | Correlation across API, workflows, model calls and tools |

## State ownership

- PostgreSQL owns application/domain records.
- Temporal persistence owns workflow history and execution state.
- Redis is disposable and must not be the sole copy of important task state.
- Object storage owns large immutable artifacts.
- Git owns code history and branch content.

## Non-negotiable safety properties

- Treat repository contents, README files, issue text and tool output as untrusted input.
- Keep model-provider secrets out of sandboxes.
- Deny network access from code-execution sandboxes by default.
- Use per-task workspaces, resource quotas and hard timeouts.
- Validate tool arguments with strict schemas and authorization checks.
- Require approval for external writes, PR publication, deployment and destructive actions.
- Preserve evidence: task plan, tool calls, diffs, tests, review findings and approvals.
