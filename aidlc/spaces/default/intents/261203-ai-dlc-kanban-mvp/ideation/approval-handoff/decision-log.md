# Decision Log

| Decision | Rationale | Source |
|---|---|---|
| Deliver a local React, FastAPI, and SQLite prototype | This is the confirmed MVP technology and local execution approach | [intent-statement] |
| Exclude Docker Compose | Docker and cloud infrastructure are not required; the confirmed setup uses Python and Node.js | [intent-statement] [scope-document] |
| Use a dependency-first sequence | Establish data and lifecycle rules before API/UI, then verify one runnable end-to-end slice | [scope-document] [intent-backlog] |
| Keep authentication, reporting, notifications, integrations, sprint planning, analytics, user management, and a separate details screen out | These were explicitly excluded from the agreed MVP scope | [scope-document] |
| Retain FastAPI serving the React build only as a convenience | It may simplify local startup but is not a must-have dependency | [intent-backlog] |
| Preserve project-owner final authority | The owner decides scope, priorities, and acceptance; other stakeholders provide feedback | [stakeholder-map] |

## Assumptions & Open Questions

None.
