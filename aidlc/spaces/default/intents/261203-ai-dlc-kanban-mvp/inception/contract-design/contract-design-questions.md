## Sources

- [desc] Initial description: "Build a working, web-based Kanban task tracker specifically designed for software development teams following the AWS AI-Driven Development Lifecycle (AI-DLC) methodology."
- [scope] Workflow-selected scope: `express`.

## Contract Decisions

- REST/HTTP is used for U3 to U2 integration.
- U1 and U2 integrate through shared in-process persistence and REST data models.
- U2 owns the public local REST contract.
- Breaking changes require Unit and contract review before implementation.
- Additive fields remain backward-compatible; consumers ignore unknown fields.
- Invalid requests return 400 or 422; unavailable SQLite returns 503; transition conflicts return 409.
- Boundary calls use a 2-second local timeout and no automatic retries for write operations.

No unresolved contract questions.
