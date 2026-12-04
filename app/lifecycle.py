"""Type-specific lifecycle paths and approval-gate policy."""

from app.constants import GATE_STAGES, WORKFLOW_PATHS


def validate_transition(unit_type: str, current_stage: str, to_stage: str) -> bool:
    """Return whether to_stage is the immediate allowed next stage."""
    path = WORKFLOW_PATHS.get(unit_type)
    if path is None or to_stage not in path:
        return False
    if current_stage not in path:
        return False
    current_index = path.index(current_stage)
    return current_index + 1 < len(path) and path[current_index + 1] == to_stage


def next_stage(unit_type: str, current_stage: str) -> str | None:
    """Return the stage after current_stage, or None at the path end."""
    path = WORKFLOW_PATHS.get(unit_type)
    if path is None or current_stage not in path:
        return None
    current_index = path.index(current_stage)
    if current_index + 1 >= len(path):
        return None
    return path[current_index + 1]


def is_gate_stage(stage: str) -> bool:
    return stage in GATE_STAGES
