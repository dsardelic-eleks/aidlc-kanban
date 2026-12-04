# Code Generation Plan

Unit: u2-lifecycle-and-approvals

## Summary

Implements type-specific AI-DLC lifecycle paths, backend transition validation, gated approval state, rejection feedback, approval decisions, and ordered history for U1's persisted work units.

Adds:
- Workflow path data and lifecycle stage/gate policy.
- Transition, approval, and history REST operations.
- Atomic current-state plus decision/history updates.

No Assumptions are required; stages, gates, and contract responses are named upstream.

## Implementation Steps

- [x] Step 1: Create runner-ready U2 test configuration and retain U1 test suite compatibility.
- [x] Step 2: Implement workflow path definitions for Feature, Bug, Refactoring, and Technical Task.
- [x] Step 3: Implement transition validation for allowed next stages and gate detection.
- [x] Step 4: Write and run lifecycle path tests for allowed moves, invalid moves, shortened Bug paths, and gate blocking.
- [x] Step 5: Implement approval/rejection business operations with required feedback and append-only decisions.
- [x] Step 6: Write and run approval tests for approve, reject, pending gate, and invalid approval/rejection cases.
- [x] Step 7: Implement transition and approval REST endpoints and ordered history responses.
- [x] Step 8: Write and run API tests for 200/404/409/422/503 behavior and atomic rollback.
- [x] Step 9: Integrate U2 with U1 SQLite repository and seed records without changing U1 CRUD behavior.
- [x] Step 10: Update code summary, traceability, and source manifest.

## Traceability

- Steps 2-4: FR1.1-FR1.4, FR8.1-FR8.3, FR9-FR10.
- Steps 5-6: FR11.1-FR11.2.
- Steps 7-8: FR16, FR13, AC3-AC6.
- Step 9: FR12-FR14.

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
