"""Shared vocabulary for unit validation and board configuration."""

UNIT_TYPES = ("Feature", "Bug", "Refactoring", "Technical Task")
ASSIGNEES = ("Alex", "Morgan", "Priya", "Sam")
APPROVAL_STATUSES = (
    "Normal",
    "Awaiting Approval",
    "Approved",
    "Changes Requested",
)

INCEPTION_STAGES = (
    "Intent Capture",
    "Scope Definition",
    "Requirements Analysis",
    "Domain Design",
    "Units Generation",
    "Contract Design",
)
CONSTRUCTION_STAGES = ("Code Generation", "Build and Test")
OPERATIONS_STAGES = ("Deployment Execution", "Observability", "Feedback")
ALL_STAGES = INCEPTION_STAGES + CONSTRUCTION_STAGES + OPERATIONS_STAGES

WORKFLOW_PATHS = {
    "Feature": ALL_STAGES,
    "Bug": (
        "Scope Definition",
        "Domain Design",
        "Code Generation",
        "Build and Test",
    ),
    "Refactoring": (
        "Intent Capture",
        "Scope Definition",
        "Domain Design",
        "Code Generation",
        "Build and Test",
    ),
    "Technical Task": (
        "Intent Capture",
        "Scope Definition",
        "Domain Design",
        "Code Generation",
        "Build and Test",
    ),
}

GATE_STAGES = ("Scope Definition", "Domain Design", "Build and Test")
PROJECT_NAME = "AI Customer Support Assistant"
SEED_UNIT_COUNT = 12

BOARD_PHASES = (
    {"name": "Inception", "stages": list(INCEPTION_STAGES)},
    {"name": "Construction", "stages": list(CONSTRUCTION_STAGES)},
    {"name": "Operations", "stages": list(OPERATIONS_STAGES)},
)
