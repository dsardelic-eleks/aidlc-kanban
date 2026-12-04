# Unit of Work

## Upstream Inputs

- components
- requirements

| Unit ID | Directory | Kind | Description | Complexity |
|---|---|---|---|---|
| U1 | u1-backend-foundation | service | FastAPI application shell, SQLite persistence, first-run seed data, and shared REST models | M |
| U2 | u2-lifecycle-and-approvals | service | Ordered workflow paths, transition validation, approval gates, rejection state, and history operations | M |
| U3 | u3-react-kanban-ui | ui | React TypeScript Kanban board, unit CRUD, drag-and-drop, approval actions, and API error handling | M |

## U1: u1-backend-foundation

- **Deployment model:** embedded application module in the local FastAPI process.
- **Responsibilities:** initialize SQLite; expose application health and base routing; implement unit, approval, and transition persistence; seed AI Customer Support Assistant only on first run.
- **Owns:** PersistenceAdapter; SQLite schema; shared REST response and validation models.
- **Implementation notes:** use a local SQLite file; transactionally create seed data; surface storage failures with actionable HTTP responses.
- **Constraints:** no Docker, AWS, authentication, analytics, reporting, or external integrations.

## U2: u2-lifecycle-and-approvals

- **Deployment model:** embedded service module in the FastAPI process.
- **Responsibilities:** implement WorkUnitLifecycle and ApprovalWorkflow behavior; validate workflow paths; enforce gate blocking; record approvals, rejections, and transitions.
- **Owns:** WorkflowPath, ApprovalDecision, and lifecycle transition policy.
- **Implementation notes:** all movement and approval operations pass through this unit; append transition and approval records with atomic current-state updates.
- **Constraints:** no frontend-only authority; rejection feedback is required.

## U3: u3-react-kanban-ui

- **Deployment model:** standalone local Vite development frontend, optionally served by FastAPI after a production build.
- **Responsibilities:** render the three phases and stage columns; render unit cards and approval state; create/delete units; move units by drag-and-drop; approve/reject gated units.
- **Owns:** BoardPresentation and BoardView state.
- **Implementation notes:** call REST endpoints, retain loading/error/empty states, and show approval status in text and color independently.
- **Constraints:** no separate card details screen, authentication UI, analytics, or reporting.
