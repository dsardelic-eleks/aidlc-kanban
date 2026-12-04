# Contract Summary

## Upstream Inputs

- unit-of-work
- unit-of-work-dependency
- components
- requirements

## Contracts Table

| # | Provider Unit | Consumer | Mechanism | Owner |
|---|---|---|---|---|
| C1 | u1-backend-foundation | u2-lifecycle-and-approvals | Shared schema + synchronous in-process calls | u1-backend-foundation |
| C2 | u2-lifecycle-and-approvals | u3-react-kanban-ui | REST/HTTP | u2-lifecycle-and-approvals |

## C1: Persistence and Shared Data Contract

```yaml shared-schema
database:
  engine: SQLite
  pragmas: [foreign_keys=ON, busy_timeout=5000]
  transaction_rule: "Every create, move, approve, reject, and delete update writes current state and history in one SQLite transaction."
tables:
  work_units:
    primary_key: id
    columns:
      id: {type: TEXT, nullable: false, unique: true}
      title: {type: TEXT, nullable: false}
      type: {type: TEXT, nullable: false, enum: [Feature, Bug, Refactoring, Technical Task]}
      assignee: {type: TEXT, nullable: false, enum: [Alex, Morgan, Priya, Sam]}
      current_stage: {type: TEXT, nullable: false}
      approval_status: {type: TEXT, nullable: false, enum: [Normal, Awaiting Approval, Approved, Changes Requested]}
  workflow_paths:
    primary_key: unit_type
    columns:
      unit_type: {type: TEXT, nullable: false, enum: [Feature, Bug, Refactoring, Technical Task]}
      ordered_stages: {type: TEXT_JSON, nullable: false}
      gate_stages: {type: TEXT_JSON, nullable: false}
  approval_decisions:
    primary_key: id
    columns:
      id: {type: TEXT, nullable: false, unique: true}
      unit_id: {type: TEXT, nullable: false, foreign_key: work_units.id, on_delete: CASCADE}
      stage: {type: TEXT, nullable: false}
      decision: {type: TEXT, nullable: false, enum: [Approve, Reject]}
      feedback: {type: TEXT, nullable: true}
      recorded_at: {type: TEXT_ISO8601, nullable: false}
  transition_history:
    primary_key: id
    columns:
      id: {type: TEXT, nullable: false, unique: true}
      unit_id: {type: TEXT, nullable: false, foreign_key: work_units.id, on_delete: CASCADE}
      from_stage: {type: TEXT, nullable: false}
      to_stage: {type: TEXT, nullable: false}
      transition_type: {type: TEXT, nullable: false, enum: [Move, Approve, Reject]}
      recorded_at: {type: TEXT_ISO8601, nullable: false}
  seed_state:
    primary_key: project_name
    columns:
      project_name: {type: TEXT, nullable: false, enum: [AI Customer Support Assistant]}
      seeded_unit_count: {type: INTEGER, nullable: false, enum: [12]}
valid_stage_values:
  Feature: [Intent Capture, Scope Definition, Requirements Analysis, Domain Design, Units Generation, Contract Design, Code Generation, Build and Test, Deployment Execution, Observability, Feedback]
  Bug: [Scope Definition, Domain Design, Code Generation, Build and Test]
  Refactoring: [Intent Capture, Scope Definition, Domain Design, Code Generation, Build and Test]
  Technical Task: [Intent Capture, Scope Definition, Domain Design, Code Generation, Build and Test]
gate_stages: [Scope Definition, Domain Design, Build and Test]
seed_behavior:
  initial_run: insert 12 units and seed_state only if seed_state is absent
  restart: never replace or append existing seeded units
atomicity:
  create: insert work_units only after title/type/assignee/stage validation
  move: validate transition, update current_stage, insert transition_history
  approve: update approval_status, insert approval_decision and transition_history
  reject: require feedback, update approval_status, insert approval_decision and transition_history
  delete: delete work_units and cascade history and decisions
failure_behavior:
  unavailable_store: HTTP 503
  constraint_violation: HTTP 409
  invalid_value: HTTP 422
```

U1 owns C1 and owns SQLite constraints. U2 consumes U1 repositories and never executes SQL directly.

## C2: Public Local REST Contract

```yaml OpenAPI
openapi: 3.0.3
info:
  title: AI-DLC Kanban API
  version: 1.0.0
components:
  schemas:
    Unit:
      type: object
      required: [id, title, type, assignee, currentStage, approvalStatus]
      properties:
        id: {type: string}
        title: {type: string, minLength: 1}
        type: {type: string, enum: [Feature, Bug, Refactoring, Technical Task]}
        assignee: {type: string, enum: [Alex, Morgan, Priya, Sam]}
        currentStage: {type: string}
        approvalStatus: {type: string, enum: [Normal, Awaiting Approval, Approved, Changes Requested]}
    UnitCreate:
      type: object
      required: [title, type, assignee, initialStage]
      properties:
        title: {type: string, minLength: 1}
        type: {type: string, enum: [Feature, Bug, Refactoring, Technical Task]}
        assignee: {type: string, enum: [Alex, Morgan, Priya, Sam]}
        initialStage: {type: string}
    UnitHistory:
      type: object
      required: [unitId, entries]
      properties:
        unitId: {type: string}
        entries:
          type: array
          items:
            type: object
            required: [id, type, fromStage, toStage, recordedAt]
            properties:
              id: {type: string}
              type: {type: string, enum: [Move, Approve, Reject]}
              fromStage: {type: string}
              toStage: {type: string}
              recordedAt: {type: string, format: date-time}
              feedback: {type: string}
    Board:
      type: object
      required: [phases, units]
      properties:
        phases:
          type: array
          items:
            type: object
            required: [name, stages]
            properties:
              name: {type: string}
              stages: {type: array, items: {type: string}}
        units:
          type: array
          items: {$ref: "#/components/schemas/Unit"}
    Error:
      type: object
      required: [code, message]
      properties:
        code: {type: string}
        message: {type: string}
paths:
  /api/units:
    get:
      responses:
        "200":
          description: Unit list; an empty database returns an empty array
          content:
            application/json:
              schema:
                type: array
                items: {$ref: "#/components/schemas/Unit"}
        "503":
          description: SQLite unavailable
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
    post:
      requestBody:
        required: true
        content:
          application/json:
            schema: {$ref: "#/components/schemas/UnitCreate"}
      responses:
        "201":
          description: Unit created
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Unit"}
        "422":
          description: Invalid title, type, assignee, or initial stage
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "503":
          description: SQLite unavailable
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
  /api/units/{unitId}:
    get:
      responses:
        "200":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Unit"}
        "404":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "503":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
    delete:
      responses:
        "204": {description: Unit deleted}
        "404":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "503":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
  /api/units/{unitId}/transitions:
    post:
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [toStage]
              properties:
                toStage: {type: string}
      responses:
        "200":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Unit"}
        "404":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "409":
          description: Transition not allowed or approval is pending
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "422":
          description: Invalid stage
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "503":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
  /api/units/{unitId}/approvals:
    post:
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required: [decision]
              properties:
                decision: {type: string, enum: [Approve, Reject]}
                feedback: {type: string}
      responses:
        "200":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Unit"}
        "404":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "409":
          description: Unit is not awaiting approval
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "422":
          description: Invalid decision or rejection without feedback
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "503":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
  /api/units/{unitId}/history:
    get:
      responses:
        "200":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/UnitHistory"}
        "404":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
        "503":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
  /api/board:
    get:
      responses:
        "200":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Board"}
        "503":
          content:
            application/json:
              schema: {$ref: "#/components/schemas/Error"}
```

## Contract Ownership Rules

- U1 owns C1 and C2 response data derived from persistence only where specified.
- U2 owns C2 HTTP paths, lifecycle semantics, validation, and error mapping.
- U3 consumes C2 and ignores unknown response fields.
- Unknown request fields are ignored for additive compatibility, while missing or invalid required fields return 422.
- Breaking changes require contract and Unit review before implementation.
- Additive fields remain backward-compatible.
- Every write operation is atomic and no write operation is retried.
- Read operations may retry only after a timeout or 503, at most twice, with no retry for 400, 404, 409, or 422.
- Timeout is 2 seconds for local operations.
- The UI must not report success until the API returns the operation's success status.

## Open Questions

No unresolved contract points.
