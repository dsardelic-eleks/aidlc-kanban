# Intent Statement

## Problem Statement

Software development teams adopting AWS AI-DLC need a single local view that represents AI-DLC phases, stages, adaptive workflows, and human approval gates; generic Kanban tools do not provide that lifecycle-aware visibility. [Q1]

## Target Customer

The primary users are software development teams adopting AWS AI-DLC. Developers need clear stage movement and approval actions, AI-DLC team leads need phase structure and transition validity, and local demonstration operators need persistence and simple startup. [Q2] [Q5]

## Success Metrics

- A functional, locally executable React, FastAPI, and SQLite prototype is delivered. [Q3]
- The prototype displays the three AI-DLC lifecycle phases and their stages. [Q3]
- Users can create, delete, and move units of work. [Q3]
- Adaptive lifecycle paths and human approval gates are enforced. [Q3]
- Data remains in SQLite across browser refreshes and application restarts. [Q3]
- The prototype contains a realistic seeded demonstration project and passes the defined functional acceptance tests. [Q3]
- Windows 11 startup instructions support a Python-and-Node.js local setup; Docker and cloud infrastructure are not required. [Q3]

## Initiative Trigger

The initiative is triggered by the need for a focused demonstration of AI-DLC-aware task tracking. [Q4]

## Initial Scope Signal

The workflow-selected internal AI-DLC scope classification is `express`; the approved custom development plan is `ai-dlc-kanban-mvp` at minimal depth. These workflow selections are separate from the product boundary confirmed below. [scope]

The first version does not include authentication, user management, analytics, reporting, notifications, external integrations, sprint planning, or a separate card details screen. Docker Compose is also outside the confirmed product scope. [Q8]

## Assumptions & Open Questions

None.
