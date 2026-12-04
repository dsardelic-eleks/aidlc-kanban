# Component Catalogue

```yaml
components:
  - name: BoardPresentation
    summary: React user interface for the lifecycle board and unit operations.
    behaviour: >
      Renders lifecycle phases and stages, cards, approval states, drag-and-drop interactions, unit creation, deletion,
      and actionable API errors. It does not decide whether a transition is valid.
    responsibilities:
      - Render the three lifecycle phases and configured stages
      - Present unit data and approval status
      - Send unit, movement, approval, and deletion actions to the REST API
    depends_on:
      - component: RestApplication
        interaction: Calls board and unit operations through HTTP
        style: sync
    dependents: []
    external_dependencies:
      - name: Web Browser
        kind: other
        purpose: Renders the React application and captures user actions
    entities:
      - name: BoardView
        identifier: boardId
        attributes: [boardId, selectedPhase, selectedStage]
        references:
          - entity: WorkUnit
            owned_by: WorkUnitLifecycle
            relationship: presents each WorkUnit in its current lifecycle stage

  - name: RestApplication
    summary: FastAPI application boundary that validates requests and coordinates domain operations.
    behaviour: >
      Exposes REST resources and maps domain outcomes to HTTP responses. It validates request shape and surfaces
      recoverable domain and persistence failures without embedding lifecycle rules.
    responsibilities:
      - Expose unit CRUD, transition, approval, history, and seed endpoints
      - Coordinate WorkUnitLifecycle, ApprovalWorkflow, and PersistenceAdapter
      - Translate validation, conflict, and storage failures into API responses
    depends_on:
      - component: WorkUnitLifecycle
        interaction: Requests validated unit transitions and current lifecycle state
        style: sync
      - component: ApprovalWorkflow
        interaction: Requests approvals, rejections, and gate status
        style: sync
      - component: PersistenceAdapter
        interaction: Loads and stores units, decisions, history, and seed data
        style: sync
    dependents:
      - component: BoardPresentation
        interaction: Board UI uses REST operations
    external_dependencies:
      - name: FastAPI
        kind: other
        purpose: HTTP API runtime
    entities: []

  - name: WorkUnitLifecycle
    summary: Core domain component for work-unit identity, workflow paths, stage state, and transition validation.
    behaviour: >
      Maintains allowed ordered stages for Feature, Bug, Refactoring, and Technical Task units. Rejects unknown or
      disallowed transitions and exposes the next approved lifecycle position.
    responsibilities:
      - Own work-unit stage and workflow-path state
      - Validate transitions against type-specific ordered paths
      - Create stable unit identities
      - Emit lifecycle state changes for persistence
    depends_on:
      - component: ApprovalWorkflow
        interaction: Checks whether a gated stage blocks forward movement
        style: sync
    dependents:
      - component: RestApplication
        interaction: REST operations invoke lifecycle rules
    external_dependencies: []
    entities:
      - name: WorkUnit
        identifier: unitId
        attributes: [unitId, title, unitType, assignee, currentStage]
        references: []
      - name: WorkflowPath
        identifier: unitType
        attributes: [unitType, orderedStages, gateStages]
        references: []

  - name: ApprovalWorkflow
    summary: Domain component for gated transitions, approval decisions, and rejection feedback.
    behaviour: >
      Blocks a unit at gated stages until an approval decision exists. Rejection requires feedback and creates a
      visible change-requested state. Decisions are append-only records.
    responsibilities:
      - Determine whether a stage is gated
      - Own the derived approvalStatus for each WorkUnit
      - Record approve and reject decisions
      - Preserve rejection feedback
      - Block or permit progress through gates
    depends_on:
      - component: PersistenceAdapter
        interaction: Stores decisions and retrieves gate history
        style: sync
    dependents:
      - component: WorkUnitLifecycle
        interaction: Lifecycle checks gate status
      - component: RestApplication
        interaction: REST approval operations use the workflow
    external_dependencies: []
    entities:
      - name: ApprovalDecision
        identifier: decisionId
        attributes: [decisionId, unitId, stage, decision, feedback, approvalStatus, recordedAt]
        references:
          - entity: WorkUnit
            owned_by: WorkUnitLifecycle
            relationship: every decision belongs to one work unit

  - name: PersistenceAdapter
    summary: SQLite-backed persistence and seed-data component.
    behaviour: >
      Persists work units, approval decisions, and transition history atomically. It seeds the AI Customer Support
      Assistant project only when no existing demo data is present and surfaces storage failures.
    responsibilities:
      - Provide unit CRUD and history storage
      - Provide append-only approval and transition storage
      - Seed exactly 12 demo units on first run
      - Preserve existing persisted data across restarts
    depends_on: []
    dependents:
      - component: RestApplication
        interaction: REST operations load and store data
      - component: ApprovalWorkflow
        interaction: Approval decisions and history are persisted
    external_dependencies:
      - name: SQLite
        kind: database
        purpose: Stores units, lifecycle positions, decisions, transition history, and seed state
    entities:
      - name: TransitionRecord
        identifier: transitionId
        attributes: [transitionId, unitId, fromStage, toStage, transitionType, recordedAt]
        references:
          - entity: WorkUnit
            owned_by: WorkUnitLifecycle
            relationship: every transition belongs to one work unit
      - name: SeedProject
        identifier: projectName
        attributes: [projectName, seededUnitCount]
        references: []
```

## Component Diagram

```mermaid
graph LR
  BoardPresentation -->|calls HTTP| RestApplication
  RestApplication -->|validates and moves units| WorkUnitLifecycle
  RestApplication -->|manages gates| ApprovalWorkflow
  RestApplication -->|loads and stores| PersistenceAdapter
  WorkUnitLifecycle -->|checks gate status| ApprovalWorkflow
  ApprovalWorkflow -->|stores decisions| PersistenceAdapter
```

## Component Summary

| Component | Purpose | Depends On | Dependents | Entities Owned |
|---|---|---|---|---|
| BoardPresentation | Render the Kanban board and capture local actions | RestApplication | None | BoardView |
| RestApplication | Own the HTTP application boundary | WorkUnitLifecycle, ApprovalWorkflow, PersistenceAdapter | BoardPresentation | None |
| WorkUnitLifecycle | Own unit state and workflow transitions | ApprovalWorkflow | RestApplication | WorkUnit, WorkflowPath |
| ApprovalWorkflow | Own gate decisions and change-request state | PersistenceAdapter | WorkUnitLifecycle, RestApplication | ApprovalDecision |
| PersistenceAdapter | Own SQLite persistence and first-run seed data | None | RestApplication, ApprovalWorkflow | TransitionRecord, SeedProject |

## Entity Ownership

| Entity | Owning Component | Identifier | Attributes | References |
|---|---|---|---|---|
| BoardView | BoardPresentation | boardId | boardId, selectedPhase, selectedStage | WorkUnit |
| WorkUnit | WorkUnitLifecycle | unitId | unitId, title, unitType, assignee, currentStage | None |
| WorkflowPath | WorkUnitLifecycle | unitType | unitType, orderedStages, gateStages | None |
| ApprovalDecision | ApprovalWorkflow | decisionId | decisionId, unitId, stage, decision, feedback, approvalStatus, recordedAt | WorkUnit |
| TransitionRecord | PersistenceAdapter | transitionId | transitionId, unitId, fromStage, toStage, transitionType, recordedAt | WorkUnit |
| SeedProject | PersistenceAdapter | projectName | projectName, seededUnitCount | None |

## External Dependencies

| Component | Dependency | Kind | Purpose |
|---|---|---|---|
| BoardPresentation | Web Browser | other | Render and interact with the React UI |
| RestApplication | FastAPI | other | Serve REST endpoints |
| PersistenceAdapter | SQLite | database | Persist application state |

## Rationale

| Component | Separation Rationale |
|---|---|
| BoardPresentation | UI rendering and interaction change independently from lifecycle rules and persistence. |
| RestApplication | HTTP integration and error translation require one explicit application boundary. |
| WorkUnitLifecycle | Ordered workflow behavior is the core changing domain policy and owns the WorkUnit aggregate. |
| ApprovalWorkflow | Approval and rejection are append-only domain decisions with gate invariants distinct from general movement. |
| PersistenceAdapter | Storage and seed behavior can change independently and remain isolated behind one adapter. |
