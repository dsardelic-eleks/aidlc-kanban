# Unit of Work Story Map

| Requirement | Implementing Unit | Directory |
|---|---|---|
| FR1.1 | U2 | u2-lifecycle-and-approvals |
| FR1.2 | U2 | u2-lifecycle-and-approvals |
| FR1.3 | U2 | u2-lifecycle-and-approvals |
| FR1.4 | U2 | u2-lifecycle-and-approvals |
| FR2 | U3 | u3-react-kanban-ui |
| FR3 | U3 | u3-react-kanban-ui |
| FR4.1 | U1; U2; U3 | u1-backend-foundation; u2-lifecycle-and-approvals; u3-react-kanban-ui |
| FR4.2 | U2; U3 | u2-lifecycle-and-approvals; u3-react-kanban-ui |
| FR4.3 | U1; U2 | u1-backend-foundation; u2-lifecycle-and-approvals |
| FR5 | U2; U3 | u2-lifecycle-and-approvals; u3-react-kanban-ui |
| FR6 | U1; U3 | u1-backend-foundation; u3-react-kanban-ui |
| FR7 | U3 | u3-react-kanban-ui |
| FR8.1 | U2; U3 | u2-lifecycle-and-approvals; u3-react-kanban-ui |
| FR8.2 | U2 | u2-lifecycle-and-approvals |
| FR8.3 | U2 | u2-lifecycle-and-approvals |
| FR9.1 | U2 | u2-lifecycle-and-approvals |
| FR9.2 | U2 | u2-lifecycle-and-approvals |
| FR10 | U2 | u2-lifecycle-and-approvals |
| FR11.1 | U2; U3 | u2-lifecycle-and-approvals; u3-react-kanban-ui |
| FR11.2 | U2; U3 | u2-lifecycle-and-approvals; u3-react-kanban-ui |
| FR12 | U1 | u1-backend-foundation |
| FR13 | U1 | u1-backend-foundation |
| FR14 | U1; U2 | u1-backend-foundation; u2-lifecycle-and-approvals |
| FR15.1 | U1 | u1-backend-foundation |
| FR15.2 | U1; U2 | u1-backend-foundation; u2-lifecycle-and-approvals |
| FR15.3 | U1 | u1-backend-foundation |
| FR16 | U1; U2 | u1-backend-foundation; u2-lifecycle-and-approvals |
| FR17 | U1; U3 | u1-backend-foundation; u3-react-kanban-ui |
| FR18 | U1; U3 | u1-backend-foundation; u3-react-kanban-ui |

## Implementation Order Within Units

1. U1: SQLite schema and migrations, REST shell, shared models, first-run seed, persistence tests.
2. U2: workflow path definitions, transition validation, approval state, history, and lifecycle tests.
3. U3: API client, board layout, unit CRUD, drag/drop, approval UI, error/empty/loading states, and UI tests.
