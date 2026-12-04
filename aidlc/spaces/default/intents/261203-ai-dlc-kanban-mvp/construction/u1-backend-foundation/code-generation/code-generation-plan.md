# Code Generation Plan

Unit: u1-backend-foundation

## Summary

Implements the FastAPI application foundation, SQLite persistence, shared REST models, seed state, and test runner readiness for the AI-DLC Kanban prototype.

Adds:
- A local SQLite database file and schema for work units, workflow paths, approval decisions, transition history, and seed state.
- FastAPI application structure and unit CRUD persistence endpoints.
- Seed data for exactly 12 AI Customer Support Assistant work units.

No Assumptions are required; assignees and lifecycle stage values are named in the approved contract.

## Implementation Steps

- [x] Step 1: Create the Python project structure and dependency manifest; define FastAPI, SQLite, Pydantic, pytest, and HTTP test dependencies.
- [x] Step 2: Bootstrap pytest and FastAPI test configuration; record and verify `python -m pytest` for this Unit.
- [x] Step 3: Implement the SQLite schema for `work_units`, `workflow_paths`, `approval_decisions`, `transition_history`, and `seed_state`, including keys and foreign-key constraints.
- [x] Step 4: Implement the first-run seed transaction for the `AI Customer Support Assistant` project and exactly 12 units.
- [x] Step 5: Implement SQLite repository/data access operations for unit create, list, get, delete, and ordered history.
- [x] Step 6: Write and run data/repository tests for create/list/get/delete, seed preservation, and unavailable-store behavior.
- [x] Step 7: Implement Pydantic request/response models and FastAPI unit CRUD endpoints from the approved contract.
- [x] Step 8: Write and run API tests for happy paths, invalid input, missing units, and SQLite failure behavior.
- [x] Step 9: Add actionable HTTP 400/404/422/503 error handling and ensure no write reports success on a rolled-back transaction.
- [x] Step 10: Add local startup instructions and document the exact test and run commands in code-summary.md.
- [x] Step 11: Generate traceability for requirements implemented by U1 and list source paths in source-manifest.json.

## Traceability

- Step 3, 4, 5, 6: FR12, FR13, FR14, FR15.1, FR15.3.
- Step 7, 8, 9: FR16, FR4.1, FR4.3, FR6, AC2, AC5, AC6.
- Step 10: FR17, FR18.

## Testing Contract

```json
{
  "version": 1,
  "methodology": "test-after",
  "source": "org",
  "ordering": "implement each applicable testable layer, then write and run that layer's tests.",
  "scope": "express",
  "test_strategy": "minimal",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "test-after",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - implement.",
      "Data model / database behavior - write and run its tests after implementation.",
      "Repository / data access - implement.",
      "Repository / data access - write and run its tests after implementation.",
      "Business logic - implement.",
      "Business logic - write and run its tests after implementation.",
      "API / endpoint - implement.",
      "API / endpoint - write and run its tests after implementation.",
      "Frontend behavior - implement.",
      "Frontend behavior - write and run its tests after implementation.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:ce2f02ea46044b6608f869d46a335f95f0cb02f9f57ff69f9bb9eec3eaffe578",
  "contract_sha256": "sha256:84a5a3e61887c7d1c1b47e52b3e4f07013bf47372f8d52d0a6cb13a845efc046"
}
```
