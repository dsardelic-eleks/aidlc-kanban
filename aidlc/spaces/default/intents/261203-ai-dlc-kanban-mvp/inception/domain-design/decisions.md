# Architecture Decisions

## ADR-001: Use a Modular Monolith

### Context

The prototype is local, small, maintained by a single AI-DLC workflow, and has no independent deployment or scaling requirement.

### Decision

Implement one FastAPI process containing five logical components. React is a separate local frontend process or may be served by FastAPI as a built asset in a convenience mode.

### Consequences

- Positive: Simple local startup and low integration overhead.
- Negative: Components are logically separated but do not receive independent deployment boundaries.
- Neutral: Unit Generation will group the code into the smallest practical implementable units.

### Alternatives Rejected

- Microservices: Rejected because independent services add process, network, and consistency cost with no prototype requirement.
- Serverless: Rejected because the app needs local SQLite and continuous local use.

### Security and Compliance

The local no-cloud scope removes external deployment exposure. The SQLite file and API remain local-only in this prototype; no authentication or regulated data processing is in scope.

## ADR-002: Own Lifecycle State in WorkUnitLifecycle

### Context

WorkUnit stage and workflow-path rules must be authoritative for both UI and API transitions.

### Decision

WorkUnitLifecycle owns WorkUnit, WorkflowPath, and ordered transition validation. RestApplication calls it for every move.

### Consequences

- Positive: Browser code cannot bypass lifecycle rules.
- Negative: The REST boundary depends on lifecycle validation for every movement operation.
- Neutral: Approval state is checked through a separate ApprovalWorkflow component.

### Alternatives Rejected

- Frontend-only rules: Rejected because they are untrusted and cannot enforce persistence/API invariants.
- ApprovalWorkflow-owned stage state: Rejected because approval decisions should not own general workflow paths.

### Security and Compliance

Workflow rules are enforced in the backend, not trusted from the browser. Approval and rejection operations have no authentication in scope, so this is a local demonstration boundary only.

## ADR-003: Store Approval and Transition Records as Append-Only History

### Context

The requirements require approval decisions and transition history to remain observable and survive restarts.

### Decision

Store approval decisions and transitions as append-only records in SQLite, while the WorkUnit record holds the current stage and approval status.

### Consequences

- Positive: Rejections, approvals, and movement history remain audit-visible.
- Negative: Current state and history require coordinated writes.
- Neutral: The adapter will use a transaction for state plus history updates.

### Alternatives Rejected

- Current-state-only storage: Rejected because transition history is required.
- Event sourcing: Rejected as unnecessary complexity for a local 12-unit demonstration.

### Security and Compliance

Append-only records improve traceability. Local SQLite data is not encrypted at rest or exposed through authentication; production controls are explicitly out of scope.

## ADR-004: Use SQLite and First-Run Seed Preservation

### Context

The MVP requires local persistence and an immediately usable demonstration.

### Decision

Use SQLite and seed exactly 12 units only when no existing seed/project data exists.

### Consequences

- Positive: Simple local setup and durable refresh/restart behavior.
- Negative: SQLite is not suitable for a multi-user production deployment.
- Neutral: Existing data will never be replaced on application restart.

### Alternatives Rejected

- JSON file storage: Rejected because atomic writes and relational history would require more custom logic.
- External database or cloud service: Rejected because it conflicts with local and no-cloud constraints.

### Security and Compliance

SQLite is not suitable for production authorization or multi-user isolation. The seed and application data remain local-only, and no credentials or secret fields are stored.
