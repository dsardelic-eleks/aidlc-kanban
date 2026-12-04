## Sources

- [scope] Workflow-selected scope: `express`.
- [memory:M1] `aidlc/spaces/default/memory/phases/inception.md#Traceability`: "Do not introduce new requirements in inception without documenting their origin"

## Decomposition Plan

### Boundary Strategy

- U1: `u1-backend-foundation` — FastAPI application, SQLite persistence, seed data, and shared REST data models. Kind: `service`.
- U2: `u2-lifecycle-and-approvals` — ordered workflow validation, approval gates, rejection state, and transition/history operations. Kind: `service`.
- U3: `u3-react-kanban-ui` — responsive board, drag-and-drop, unit CRUD, approval actions, and API error handling. Kind: `ui`.

### Dependency Structure

- U2 depends on U1.
- U3 depends on U2.
- U1 has no unit dependencies.

This is a coarse-to-deliverable decomposition: persistence and runtime foundations first, lifecycle/API behavior second, and the user-facing board last.

### Scope of Construction Artifacts

The service Units will carry service design and test artifacts. The UI Unit will carry UI and test artifacts. No separate contract or packaging Unit is needed for this prototype.

- [Answer]: Approve Plan
