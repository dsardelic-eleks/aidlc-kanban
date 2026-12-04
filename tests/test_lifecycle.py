import pytest

from app.lifecycle import is_gate_stage, validate_transition


@pytest.mark.parametrize(
    ("unit_type", "current_stage", "to_stage", "allowed"),
    [
        ("Feature", "Intent Capture", "Scope Definition", True),
        ("Feature", "Intent Capture", "Domain Design", False),
        ("Bug", "Scope Definition", "Domain Design", True),
        ("Bug", "Intent Capture", "Scope Definition", False),
        ("Refactoring", "Intent Capture", "Scope Definition", True),
        ("Technical Task", "Build and Test", "Deployment Execution", False),
    ],
)
def test_workflow_transition_validation(
    unit_type,
    current_stage,
    to_stage,
    allowed,
):
    assert validate_transition(unit_type, current_stage, to_stage) is allowed


def test_gate_stages_are_identified():
    assert is_gate_stage("Scope Definition")
    assert is_gate_stage("Domain Design")
    assert is_gate_stage("Build and Test")
    assert not is_gate_stage("Intent Capture")
