# Requirements

## Intent Analysis

Deliver a local lifecycle-aware Kanban prototype that makes AI-DLC phases, stages, adaptive work paths, and approval gates visible for software development teams.

## Sources

- Intent: [intent-statement.md](../../ideation/intent-capture/intent-statement.md)
- Scope: [scope-document.md](../../ideation/scope-definition/scope-document.md)

## Functional Requirements

### Board and Lifecycle Display

- **FR1:** The system shall display Inception, Construction, and Operations as three visually grouped lifecycle phases.
  - **FR1.1:** Inception shall contain Intent Capture, Scope Definition, Requirements Analysis, Domain Design, Units Generation, and Contract Design columns.
  - **FR1.2:** Construction shall contain Code Generation and Build and Test columns.
  - **FR1.3:** Operations shall contain Deployment Execution, Observability, and Feedback columns.
  - **FR1.4:** The system shall support these ordered workflow paths:
    - Feature: Intent Capture -> Scope Definition -> Requirements Analysis -> Domain Design -> Units Generation -> Contract Design -> Code Generation -> Build and Test -> Deployment Execution -> Observability -> Feedback.
    - Bug: Scope Definition -> Domain Design -> Code Generation -> Build and Test; it may skip Intent Capture, Requirements Analysis, Units Generation, Contract Design, Deployment Execution, Observability, and Feedback.
    - Refactoring: Intent Capture -> Scope Definition -> Domain Design -> Code Generation -> Build and Test.
    - Technical Task: Intent Capture -> Scope Definition -> Domain Design -> Code Generation -> Build and Test.
- **FR2:** The system shall render cards in the stage column matching each unit's current lifecycle position.
- **FR3:** The system shall provide a clean, responsive, single-page web interface for the board.

### Unit Management

- **FR4:** The system shall allow users to create a work unit.
  - **FR4.1:** A created unit shall require a title, type, assignee, and initial lifecycle stage; the system shall generate a stable unique ID automatically.
  - **FR4.2:** The supported unit types shall be Feature, Bug, Refactoring, and Technical Task.
  - **FR4.3:** A create request shall reject blank titles, unsupported unit types, unknown assignees, and unknown initial stages.
- **FR5:** The system shall display ID, title, type, assignee, lifecycle stage, and approval status on each card.
- **FR6:** The system shall allow users to delete an existing work unit.
- **FR7:** The system shall not provide a separate card details screen.

### Adaptive Transitions

- **FR8:** The backend shall validate every unit-stage transition against the unit type's applicable ordered workflow path.
  - **FR8.1:** A frontend drag-and-drop action shall be rejected by the backend when the proposed stage is not allowed next.
  - **FR8.2:** Simple Bug workflow paths may omit planning stages that are unnecessary.
  - **FR8.3:** Feature workflow paths may use a more comprehensive stage sequence.
- **FR9:** A transition to a stage with an approval gate shall set the unit status to awaiting approval.
  - **FR9.1:** Scope Definition and the first architecture gate before Code Generation shall require approval.
  - **FR9.2:** Final Acceptance after successful Build and Test shall require approval.
- **FR10:** A unit awaiting approval shall not advance beyond the gate.
- **FR11:** An authorized local user shall be able to approve or reject a gated unit directly from the board.
  - **FR11.1:** Approval shall record the decision and allow the unit to continue to the next allowed stage.
  - **FR11.2:** Rejection shall require feedback text, record a change-request decision, and display a visibly requested-changes state.

### Persistence and History

- **FR12:** SQLite shall persist work units and their lifecycle positions.
- **FR13:** SQLite shall persist approval decisions and the unit transition history.
- **FR14:** Created, moved, approved, rejected, and deleted state shall survive browser refreshes and application restarts.
- **FR15:** The application shall seed a fictional project named AI Customer Support Assistant automatically.
  - **FR15.1:** The seed shall contain exactly 12 realistic units distributed across lifecycle phases and stages.
  - **FR15.2:** The seed shall include normal progression, pending approval, rejected work, and shortened-workflow examples.
  - **FR15.3:** Seed data shall not replace existing persisted data on restart.

### Runtime and API

- **FR16:** FastAPI shall expose REST endpoints for unit CRUD, transition, approval, and history operations.
- **FR17:** The application shall run locally on Windows 11 with documented Python and Node.js setup.
- **FR18:** FastAPI may serve the compiled React frontend in one local process, but separate local development processes remain supported.

## Acceptance Criteria

### AC1 - Board Rendering

- Given a running application with seed data
- When the board loads
- Then the Inception, Construction, and Operations phases are visible
- And each phase contains its configured stage columns
- And the 12 seeded units appear in valid lifecycle positions
- And at least one unit shows normal progression
- And at least one unit shows awaiting approval
- And at least one unit shows requested changes
- And at least one Bug unit occupies a shortened workflow path

### AC2 - Unit CRUD

- Given a valid unit creation request
- When the title, type, assignee, and initial stage are provided
- Then the unit is created with a generated stable ID and appears on the board

- Given a create request with a blank title or unsupported type
- When the request is submitted
- Then the API rejects it with a validation error
- And no unit record is created

- Given an existing unit
- When it is deleted
- Then it is removed from the board and its persisted record

### AC3 - Valid and Invalid Movement

- Given a unit on a stage that has an allowed next stage
- When a valid move is requested
- Then the backend records the transition and updates the board

- Given a unit on a stage without an allowed proposed transition
- When a drag-and-drop move is requested
- Then the backend rejects it and the unit remains in its original stage

### AC4 - Approval Gate

- Given a unit moved to an approval-gated stage
- When the transition is submitted
- Then the unit status becomes awaiting approval
- And further forward movement is blocked until approval

- Given a unit awaiting approval
- When it is rejected with feedback text
- Then a change-requested status and visible feedback are persisted
- And the unit cannot move beyond the gate until an authorized approval is recorded

### AC5 - Persistence

- Given any successful create, move, approve, or reject operation
- When the browser refreshes or the application restarts
- Then the current lifecycle state, approval data, and history remain available

- Given an existing unit
- When the unit is deleted and the browser refreshes or application restarts
- Then the unit remains deleted and does not reappear

### AC6 - Error Handling

- Given invalid unit input or an unavailable SQLite store
- When an operation is attempted
- Then the API returns an actionable error
- And no false success is reported

## Non-Functional Requirements

- **NFR1:** CRUD and transition operations shall complete within 2 seconds in a local browser session with 12 seeded units.
- **NFR2:** The documented Windows 11 startup shall use Python and Node.js and shall not require Docker or AWS.
- **NFR3:** The interface shall remain usable at a desktop browser width and shall expose approval status without relying on color alone.
- **NFR4:** Invalid input shall be validated by the backend and shall not create partial records.
- **NFR5:** SQLite write failures shall be surfaced to the caller and shall not be reported as successful operations.
- **NFR6:** Authentication, authorization accounts, analytics, reporting, notifications, external integrations, and sprint planning shall not be implemented.
- **NFR7:** The implementation shall include automated functional tests covering happy paths and at least two error or edge cases.

## Constraints

- React with TypeScript for the frontend.
- Python FastAPI for the backend.
- SQLite for persistence.
- Local Windows 11 development.
- No Docker Compose requirement.
- No AWS cloud services.

## Assumptions

- The application is a local demonstration with a single local operator; concurrent multi-user authorization is out of scope.
- The official AI-DLC stage names are represented from the methodology's lifecycle phase structure, pending architecture confirmation.
- A simple card can be identified from an ID that remains stable for its lifetime.

## Out of Scope

- Authentication and user management.
- Analytics and reporting.
- Notifications.
- External project-management integrations.
- Sprint planning.
- Docker Compose.
- AWS deployment.
- Separate card details screen.
- Production availability, scaling, or enterprise authorization targets.

## Open Questions

None.
