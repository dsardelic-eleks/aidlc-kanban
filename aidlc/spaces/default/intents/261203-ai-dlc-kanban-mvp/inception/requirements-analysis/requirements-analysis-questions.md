## Sources

- [desc] Initial description: "Build a working, web-based Kanban task tracker specifically designed for software development teams following the AWS AI-Driven Development Lifecycle (AI-DLC) methodology."
- [scope] Workflow-selected scope: `express`.
- [memory:M1] `aidlc/spaces/default/memory/phases/inception.md#Requirements Quality`: "Requirements must be testable and verifiable — each requirement must have a clear pass/fail criterion"
- [memory:M2] `aidlc/spaces/default/memory/phases/inception.md#Requirements Quality`: "Avoid ambiguous language (\"fast\", \"easy\", \"user-friendly\") unless paired with a measurable threshold"

## Q1. Which official AI-DLC stages and workflow paths must appear on the board?

- A. Use the three project phases with their official stage names and support a Feature path, a Bugfix path, a Refactoring path, and a Technical Task path.
- B. Use only generic columns named Backlog, In Progress, and Done.
- C. Use only Inception and Construction phases.
- D. Hard-code one fixed stage sequence for every unit type.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. Use the three project phases with their official stage names and support a Feature path, a Bugfix path, a Refactoring path, and a Technical Task path.

## Q2. What unit data is required for create, display, and persistence?

- A. ID, title, unit type, assignee, lifecycle stage, approval status, and persisted transition history.
- B. ID and title only.
- C. Title and assignee only.
- D. Full sprint and reporting metadata.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. ID, title, unit type, assignee, lifecycle stage, approval status, and persisted transition history.

## Q3. How should a gated transition behave for approval and rejection?

- A. Moving to a gate sets awaiting approval; it cannot move forward until approved, and rejection requires a change-request state with visible feedback.
- B. Approval is informational only and never blocks movement.
- C. Rejection deletes the unit.
- D. Approval requires a separate account and notification.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. Moving to a gate sets awaiting approval; it cannot move forward until approved, and rejection requires a change-request state with visible feedback.

## Q4. What stage-transition validation rules are expected for each workflow path?

- A. Each unit follows a type-specific ordered path; only allowed next stages are accepted, and frontend drag/drop calls the backend as the authority.
- B. Any drag/drop movement is accepted regardless of stage order.
- C. Validation occurs only in the browser.
- D. Rules are configurable by external administrators.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. Each unit follows a type-specific ordered path; only allowed next stages are accepted, and frontend drag/drop calls the backend as the authority.

## Q5. What local runtime behavior is acceptable?

- A. React and FastAPI run with separate local development processes, optionally with FastAPI serving a built React frontend; Docker Compose is excluded.
- B. Docker Compose is mandatory.
- C. The application must run only on AWS.
- D. A static HTML file is sufficient.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. React and FastAPI run with separate local development processes, optionally with FastAPI serving a built React frontend; Docker Compose is excluded.

## Q6. What acceptance result is required for the 12-unit demonstration project?

- A. It starts seeded with 12 units across normal, pending approval, rejected, and shortened-workflow examples, and remains usable after refresh/restart.
- B. Seed data may be empty.
- C. The demo needs external project-management synchronization.
- D. The demo must include analytics and reports.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. It starts seeded with 12 units across normal, pending approval, rejected, and shortened-workflow examples, and remains usable after refresh/restart.

## Q7. What NFR targets should apply to this local prototype?

- A. CRUD and transition actions return within 2 seconds for the local demo with 12 seeded units; startup instructions succeed on Windows 11; invalid input and storage failures are surfaced; no authentication is implemented.
- B. 99.9 percent availability across 30 days.
- C. Enterprise multi-user authorization and audit reporting.
- D. Sub-second response for an unspecified large global deployment.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. CRUD and transition actions return within 2 seconds for the local demo with 12 seeded units; startup instructions succeed on Windows 11; invalid input and storage failures are surfaced; no authentication is implemented.
