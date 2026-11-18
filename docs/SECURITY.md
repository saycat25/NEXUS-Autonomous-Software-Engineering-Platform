# Security model and current limitations

NEXUS is currently a local-first development foundation, not a hardened multi-tenant service.

## Current safeguards
- Repository scanning is read-only and uses Python AST; it never imports target modules.
- Requested paths are resolved and checked against `NEXUS_WORKSPACE_ROOT`.
- Symlinked files and directories are skipped by the scanner.
- File-count and per-file byte limits bound scan work.
- DeepSeek credentials are loaded from environment configuration and must never be committed.
- The API should remain bound to `127.0.0.1` until authentication and authorization are implemented.

## Not implemented yet
- Authentication, organization isolation and authorization.
- Untrusted-code execution sandbox.
- GitHub App installation and scoped tokens.
- Tool broker, approval workflow and audit persistence.
- Production secrets management and rate limiting.

Do not expose this API publicly or use it to execute untrusted code. Future execution workers must be isolated from the API, database, host credentials and internal network. A normal Docker container alone is not considered a sufficient security boundary for hostile workloads.
