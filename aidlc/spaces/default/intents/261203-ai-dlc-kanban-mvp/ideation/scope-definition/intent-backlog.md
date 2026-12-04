# Intent Backlog

## Prioritized Proto-Units

| Priority | Proto-Unit | Value / Outcome | Dependencies | Source |
|---|---|---|---|---|
| Must | Lifecycle board and seeded project | Users can see AI-DLC phases, stages, and 12 realistic units of work | Persistence and seed data | [Q1] [Q2] |
| Must | Unit management | Users can create, delete, move, and identify work units | Lifecycle board and persistence | [Q1] [Q2] |
| Must | Lifecycle transition rules | The backend validates adaptive paths and rejects invalid movement | Unit and stage data model | [Q1] [Q2] [Q3] |
| Must | Human approval workflow | Gated transitions require approve/reject decisions and visibly retain change-request state | Lifecycle transition rules | [Q1] [Q2] [Q3] |
| Must | SQLite persistence and history | Units, positions, decisions, and transitions survive refresh and restart | Data model and lifecycle rules | [Q1] [Q2] [Q3] |
| Should | Local frontend serving convenience | FastAPI may serve the compiled React frontend for simple demonstration startup | API and React build | [Q2] |
| Won't | Docker Compose and excluded project features | Authentication, analytics, reporting, notifications, integrations, sprint planning, and card details remain outside this MVP | None | [Q2] [memory:M1] |

## Delivery Sequence

1. Data model, seed data, and lifecycle transition rules. [Q3] [Q4]
2. REST API and transition/approval operations. [Q3] [Q4]
3. React Kanban UI and unit interactions. [Q3] [Q4]
4. End-to-end local startup, persistence, and functional test verification. [Q1] [Q5]

## Assumptions & Open Questions

None.
