import { useState } from "react";
import type { HistoryEntry, Unit } from "../types";

export interface UnitCardProps {
  unit: Unit;
  onDelete: (unit: Unit) => void;
  onApprove: (unit: Unit) => void;
  onReject: (unit: Unit, feedback: string) => void;
  onLoadHistory: (unit: Unit) => Promise<HistoryEntry[]>;
}

export function UnitCard({
  unit,
  onDelete,
  onApprove,
  onReject,
  onLoadHistory,
}: UnitCardProps) {
  const [feedback, setFeedback] = useState("");
  const [history, setHistory] = useState<HistoryEntry[] | null>(null);
  const [historyError, setHistoryError] = useState("");
  const canDecide =
    unit.approvalStatus === "Awaiting Approval" ||
    unit.approvalStatus === "Changes Requested";

  async function showHistory() {
    setHistoryError("");
    try {
      setHistory(await onLoadHistory(unit));
    } catch (error) {
      setHistoryError(
        error instanceof Error ? error.message : "Unable to load unit history.",
      );
    }
  }

  return (
    <article
      className="unit-card"
      data-testid={`unit-card-${unit.id}`}
      draggable={!canDecide}
      onDragStart={(event) => {
        event.dataTransfer.setData("text/plain", unit.id);
        event.dataTransfer.effectAllowed = "move";
      }}
      aria-label={`${unit.title}, ${unit.type}`}
    >
      <div className="unit-card__heading">
        <h4>{unit.title}</h4>
        <button
          type="button"
          className="icon-button delete-button"
          data-testid="unit-delete-button"
          aria-label={`Delete ${unit.title}`}
          onClick={() => onDelete(unit)}
        >
          Delete
        </button>
      </div>
      <dl className="unit-card__fields">
        <div><dt>ID</dt><dd>{unit.id}</dd></div>
        <div><dt>Type</dt><dd>{unit.type}</dd></div>
        <div><dt>Assignee</dt><dd>{unit.assignee}</dd></div>
        <div><dt>Stage</dt><dd>{unit.currentStage}</dd></div>
      </dl>
      <span
        className={`status-badge status-${unit.approvalStatus
          .toLowerCase()
          .replaceAll(" ", "-")}`}
        data-testid="unit-approval-status"
      >
        {unit.approvalStatus}
      </span>
      {canDecide && (
        <div className="approval-controls" data-testid="approval-controls">
          <label className="sr-only" htmlFor={`feedback-${unit.id}`}>
            Rejection feedback for {unit.title}
          </label>
          <input
            id={`feedback-${unit.id}`}
            data-testid="unit-rejection-feedback"
            value={feedback}
            onChange={(event) => setFeedback(event.target.value)}
            placeholder="Feedback required to reject"
          />
          <div className="approval-controls__buttons">
            <button
              type="button"
              className="button button--primary"
              data-testid="unit-approve-button"
              onClick={() => onApprove(unit)}
            >
              Approve
            </button>
            <button
              type="button"
              className="button button--secondary"
              data-testid="unit-reject-button"
              disabled={!feedback.trim()}
              onClick={() => onReject(unit, feedback.trim())}
            >
              Request changes
            </button>
          </div>
        </div>
      )}
      <button
        type="button"
        className="text-button"
        data-testid="unit-history-button"
        onClick={() => void showHistory()}
      >
        {history === null ? "Show history" : "Refresh history"}
      </button>
      {historyError && <p className="inline-error">{historyError}</p>}
      {history && (
        <ol className="history-list" data-testid="unit-history">
          {history.length === 0 ? (
            <li>No history yet.</li>
          ) : (
            history.map((entry) => (
              <li key={entry.id}>
                <strong>{entry.type}</strong>: {entry.fromStage} → {entry.toStage}
                {entry.feedback && <p>Feedback: {entry.feedback}</p>}
              </li>
            ))
          )}
        </ol>
      )}
    </article>
  );
}
