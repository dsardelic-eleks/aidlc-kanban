import { useCallback, useEffect, useMemo, useState } from "react";
import { api } from "./api";
import { ASSIGNEES, UNIT_TYPES } from "./types";
import type { Board, HistoryEntry, Unit, UnitCreate, UnitType } from "./types";
import { StageColumn } from "./components/StageColumn";

const STAGES_BY_TYPE: Record<UnitType, string[]> = {
  Feature: [
    "Intent Capture",
    "Scope Definition",
    "Requirements Analysis",
    "Domain Design",
    "Units Generation",
    "Contract Design",
    "Code Generation",
    "Build and Test",
    "Deployment Execution",
    "Observability",
    "Feedback",
  ],
  Bug: ["Scope Definition", "Domain Design", "Code Generation", "Build and Test"],
  Refactoring: [
    "Intent Capture",
    "Scope Definition",
    "Domain Design",
    "Code Generation",
    "Build and Test",
  ],
  "Technical Task": [
    "Intent Capture",
    "Scope Definition",
    "Domain Design",
    "Code Generation",
    "Build and Test",
  ],
};

const EMPTY_BOARD: Board = { phases: [], units: [] };

function replaceUnit(units: Unit[], replacement: Unit): Unit[] {
  return units.map((unit) => (unit.id === replacement.id ? replacement : unit));
}

export default function App() {
  const [board, setBoard] = useState<Board>(EMPTY_BOARD);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [title, setTitle] = useState("");
  const [unitType, setUnitType] = useState<UnitType>("Feature");
  const [assignee, setAssignee] = useState<(typeof ASSIGNEES)[number]>("Alex");
  const [initialStage, setInitialStage] = useState("Intent Capture");

  const availableStages = useMemo(() => STAGES_BY_TYPE[unitType], [unitType]);

  const loadBoard = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setBoard(await api.getBoard());
    } catch (loadError) {
      setError(
        loadError instanceof Error
          ? loadError.message
          : "The board could not be loaded. Check that the API is running.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadBoard();
  }, [loadBoard]);

  function handleTypeChange(nextType: UnitType) {
    setUnitType(nextType);
    setInitialStage(STAGES_BY_TYPE[nextType][0]);
  }

  async function createUnit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setNotice("");
    const newUnit: UnitCreate = {
      title: title.trim(),
      type: unitType,
      assignee,
      initialStage,
    };
    try {
      const created = await api.createUnit(newUnit);
      setBoard((current) => ({ ...current, units: [...current.units, created] }));
      setTitle("");
      setNotice(`Created “${created.title}”.`);
    } catch (operationError) {
      setError(
        operationError instanceof Error
          ? operationError.message
          : "The unit could not be created.",
      );
    } finally {
      setBusy(false);
    }
  }

  async function deleteUnit(unit: Unit) {
    setBusy(true);
    setError("");
    setNotice("");
    try {
      await api.deleteUnit(unit.id);
      setBoard((current) => ({
        ...current,
        units: current.units.filter((item) => item.id !== unit.id),
      }));
      setNotice(`Deleted “${unit.title}”.`);
    } catch (operationError) {
      setError(
        operationError instanceof Error
          ? operationError.message
          : "The unit could not be deleted.",
      );
    } finally {
      setBusy(false);
    }
  }

  async function moveUnit(unitId: string, toStage: string) {
    const unit = board.units.find((item) => item.id === unitId);
    if (!unit || unit.currentStage === toStage) {
      return;
    }
    setError("");
    setNotice("");
    try {
      const moved = await api.transitionUnit(unitId, toStage);
      setBoard((current) => ({
        ...current,
        units: replaceUnit(current.units, moved),
      }));
      setNotice(`Moved “${moved.title}” to ${moved.currentStage}.`);
    } catch (operationError) {
      setError(
        operationError instanceof Error
          ? operationError.message
          : "The requested move was rejected.",
      );
    }
  }

  async function decideApproval(
    unit: Unit,
    decision: "Approve" | "Reject",
    feedback?: string,
  ) {
    setError("");
    setNotice("");
    try {
      const updated = await api.decideApproval(unit.id, decision, feedback);
      setBoard((current) => ({
        ...current,
        units: replaceUnit(current.units, updated),
      }));
      setNotice(
        decision === "Approve"
          ? `Approved “${unit.title}”.`
          : `Changes requested for “${unit.title}”.`,
      );
    } catch (operationError) {
      setError(
        operationError instanceof Error
          ? operationError.message
          : "The approval decision could not be saved.",
      );
    }
  }

  async function loadHistory(unit: Unit): Promise<HistoryEntry[]> {
    return (await api.getHistory(unit.id)).entries;
  }

  return (
    <main className="app-shell">
      <header className="page-header">
        <div>
          <p className="eyebrow">AI-DLC WORKFLOW</p>
          <h1>Kanban board</h1>
          <p className="page-subtitle">
            Follow work from inception through construction and operations.
          </p>
        </div>
        <span className="board-total" data-testid="board-unit-count">
          {board.units.length} {board.units.length === 1 ? "unit" : "units"}
        </span>
      </header>

      <section className="create-panel" aria-labelledby="create-heading">
        <div className="create-panel__intro">
          <div>
            <p className="eyebrow">WORK MANAGEMENT</p>
            <h2 id="create-heading">Add a work unit</h2>
          </div>
        </div>
        <form
          className="create-form"
          data-testid="unit-create-form"
          onSubmit={(event) => void createUnit(event)}
        >
          <label>
            Title
            <input
              data-testid="unit-title-input"
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              placeholder="e.g. Build customer intake flow"
              required
              maxLength={200}
            />
          </label>
          <label>
            Type
            <select
              data-testid="unit-type-select"
              value={unitType}
              onChange={(event) => handleTypeChange(event.target.value as UnitType)}
            >
              {UNIT_TYPES.map((type) => <option key={type}>{type}</option>)}
            </select>
          </label>
          <label>
            Assignee
            <select
              data-testid="unit-assignee-select"
              value={assignee}
              onChange={(event) =>
                setAssignee(event.target.value as (typeof ASSIGNEES)[number])
              }
            >
              {ASSIGNEES.map((person) => <option key={person}>{person}</option>)}
            </select>
          </label>
          <label>
            Initial stage
            <select
              data-testid="unit-initial-stage-select"
              value={initialStage}
              onChange={(event) => setInitialStage(event.target.value)}
            >
              {availableStages.map((stage) => <option key={stage}>{stage}</option>)}
            </select>
          </label>
          <button
            type="submit"
            className="button button--primary create-button"
            data-testid="unit-create-button"
            disabled={busy || !title.trim()}
          >
            Create unit
          </button>
        </form>
      </section>

      {error && (
        <div className="alert alert--error" role="alert" data-testid="api-error">
          <span>{error}</span>
          <button
            type="button"
            className="text-button"
            data-testid="board-retry-button"
            onClick={() => void loadBoard()}
          >
            Reload board
          </button>
        </div>
      )}
      {notice && (
        <p className="alert alert--success" role="status" data-testid="operation-notice">
          {notice}
        </p>
      )}

      {loading ? (
        <div className="loading-state" role="status" data-testid="board-loading">
          <span className="spinner" aria-hidden="true" />
          Loading your board…
        </div>
      ) : board.units.length === 0 && !error ? (
        <div className="empty-board" data-testid="board-empty">
          <span aria-hidden="true" className="empty-board__icon">◇</span>
          <h2>Your board is ready</h2>
          <p>Create a work unit to start tracking its lifecycle.</p>
        </div>
      ) : board.units.length > 0 ? (
        <div className="lifecycle-board" data-testid="lifecycle-board">
          {board.phases.map((phase, index) => (
            <section
              className={`phase-section phase-section--${index + 1}`}
              key={phase.name}
              data-testid={`phase-${phase.name.toLowerCase()}`}
            >
              <header className="phase-heading">
                <span className="phase-step">0{index + 1}</span>
                <div>
                  <h2>{phase.name}</h2>
                  <p>{phase.stages.length} lifecycle stages</p>
                </div>
              </header>
              <div className="phase-columns">
                {phase.stages.map((stage) => (
                  <StageColumn
                    key={stage}
                    stage={stage}
                    units={board.units.filter((unit) => unit.currentStage === stage)}
                    onDropUnit={(unitId, destination) => void moveUnit(unitId, destination)}
                    onDelete={(unit) => void deleteUnit(unit)}
                    onApprove={(unit) => void decideApproval(unit, "Approve")}
                    onReject={(unit, feedback) =>
                      void decideApproval(unit, "Reject", feedback)
                    }
                    onLoadHistory={loadHistory}
                  />
                ))}
              </div>
            </section>
          ))}
        </div>
      ) : null}
      <footer className="page-footer">
        <span>AI-DLC Kanban</span>
        <span>Drag a card to request a lifecycle move</span>
      </footer>
    </main>
  );
}
