# Scope Document

## Upstream Inputs

- intent-statement

## Scope Summary

Build a locally executable AI-DLC Kanban prototype for software development teams adopting AWS AI-DLC. [Q1]

## Must Have

- A single-page Kanban board showing the Inception, Construction, and Operations lifecycle phases and their stages. [Q1] [Q2]
- Unit cards with ID, title, supported unit type, assignee, and approval status. [Q1] [Q2]
- Unit creation and deletion without a separate card-details screen. [Q1] [Q2]
- Drag-and-drop unit movement between stages. [Q1] [Q2]
- Adaptive lifecycle paths that allow simple bug fixes to skip unnecessary stages and route complex features through comprehensive stages. [Q1] [Q2]
- Backend validation of stage transitions against the applicable lifecycle path. [Q1] [Q2]
- Explicit approval decisions for gated transitions and rejection/change-request state on affected cards. [Q1] [Q2]
- SQLite persistence for units, lifecycle positions, approval decisions, and transition history. [Q1] [Q2]
- A seeded project named AI Customer Support Assistant with 12 realistic units covering normal, pending, rejected, and shortened workflows. [Q1] [Q2]
- Windows 11 local startup instructions using Python and Node.js. [Q1] [Q2]

## Nice to Have

- FastAPI serving the compiled React frontend in a convenient single-process demonstration mode. [Q2]

## Out of Scope

- Docker Compose local execution. [Q2]
- Authentication and user management. [Q2]
- Analytics and reporting. [Q2]
- Notifications. [Q2]
- External project-management integrations. [Q2]
- Sprint planning. [Q2]
- A separate card details panel or screen. [Q2]

## Dependencies and Sequencing

Persistence and seed data support units and history; lifecycle rules support valid movement and approval; the React frontend consumes the REST API; and FastAPI and SQLite configuration support local startup. [Q3]

Delivery follows dependency-first sequencing: establish data and lifecycle rules, then the API and UI, and finish with a runnable end-to-end slice. [Q4]

## Acceptance Boundary

The MVP is complete when the full prototype scope passes the defined functional acceptance tests and runs locally on Windows 11 with documented Python and Node.js startup instructions. [Q1] [Q5]

## Assumptions & Open Questions

None.
