## Sources

- [scope] Workflow-selected scope: `express`.

## Q1. How should the domain components be separated?

- A. Separate UI presentation, work-unit lifecycle rules, approval decisions, persistence/seed data, and REST application orchestration.
- B. Place all lifecycle and persistence logic in one frontend component.
- C. Create one component per AI-DLC stage.
- D. Use externally hosted microservices.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. Separate UI presentation, work-unit lifecycle rules, approval decisions, persistence/seed data, and REST application orchestration.

## Q2. Which component owns work-unit state and transitions?

- A. WorkUnitLifecycle owns unit state, workflow paths, and allowed transitions.
- B. BoardPresentation owns transition state.
- C. PersistenceAdapter owns all transition rules.
- D. ApprovalWorkflow owns unit stage state.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. WorkUnitLifecycle owns unit state, workflow paths, and allowed transitions.

## Q3. How should approval decisions relate to transitions?

- A. ApprovalWorkflow owns approval decisions and gate status, while WorkUnitLifecycle validates and applies movement.
- B. Approval decisions are derived only in the frontend.
- C. ApprovalWorkflow owns work-unit stage fields directly.
- D. Approval decisions are stored outside the workflow domain.
- E. Not yet defined
- X. Other (please specify)
- [Answer]: A. ApprovalWorkflow owns approval decisions and gate status, while WorkUnitLifecycle validates and applies movement.
