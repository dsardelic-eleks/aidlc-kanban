"""U2 application service: lifecycle policy plus U1 persistence operations."""

from app.lifecycle import next_stage, validate_transition
from app.repository import UnitRepository


GATE_STAGES = {"Scope Definition", "Domain Design", "Build and Test"}


class LifecycleService:
    def __init__(self, repository: UnitRepository):
        self.repository = repository

    def move(self, unit_id: str, to_stage: str) -> dict[str, str] | None:
        unit = self.repository.get_unit(unit_id)
        if unit is None:
            return None
        if not validate_transition(unit["type"], unit["currentStage"], to_stage):
            raise ValueError("transition not allowed")
        if unit["approvalStatus"] in ("Awaiting Approval", "Changes Requested"):
            raise ValueError("approval pending")
        return self.repository.move_unit(unit_id, to_stage)

    def decide(
        self,
        unit_id: str,
        decision: str,
        feedback: str | None,
    ) -> dict[str, str] | None:
        unit = self.repository.get_unit(unit_id)
        if unit is None:
            return None
        if unit["approvalStatus"] not in ("Awaiting Approval", "Changes Requested"):
            raise ValueError("approval not pending")
        if decision == "Reject":
            if not feedback or not feedback.strip():
                raise ValueError("rejection feedback required")
        return self.repository.decide_approval(unit_id, decision, feedback)

    def history(self, unit_id: str) -> list[dict[str, str]] | None:
        if self.repository.get_unit(unit_id) is None:
            return None
        return self.repository.list_history(unit_id)
