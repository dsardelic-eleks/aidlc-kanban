import type { DragEvent } from "react";
import type { Unit } from "../types";
import { UnitCard } from "./UnitCard";

interface StageColumnProps {
  stage: string;
  units: Unit[];
  onDropUnit: (unitId: string, stage: string) => void;
  onDelete: (unit: Unit) => void;
  onApprove: (unit: Unit) => void;
  onReject: (unit: Unit, feedback: string) => void;
  onLoadHistory: UnitCardProps["onLoadHistory"];
}

import type { UnitCardProps } from "./UnitCard";

export function StageColumn({
  stage,
  units,
  onDropUnit,
  onDelete,
  onApprove,
  onReject,
  onLoadHistory,
}: StageColumnProps) {
  function handleDrop(event: DragEvent<HTMLElement>) {
    event.preventDefault();
    const unitId =
      event.dataTransfer.getData("text/plain") ||
      event.dataTransfer.getData("text");
    if (unitId) {
      onDropUnit(unitId, stage);
    }
  }

  return (
    <section
      className="stage-column"
      data-testid={`stage-column-${stage.toLowerCase().replaceAll(" ", "-")}`}
      onDragOver={(event) => event.preventDefault()}
      onDrop={handleDrop}
      aria-label={`${stage} stage`}
    >
      <header className="stage-column__heading">
        <h3>{stage}</h3>
        <span className="stage-count" aria-label={`${units.length} units`}>
          {units.length}
        </span>
      </header>
      <div className="stage-column__cards">
        {units.map((unit) => (
          <UnitCard
            key={unit.id}
            unit={unit}
            onDelete={onDelete}
            onApprove={onApprove}
            onReject={onReject}
            onLoadHistory={onLoadHistory}
          />
        ))}
        {units.length === 0 && (
          <p className="stage-empty" data-testid="stage-empty">
            Drop a unit here
          </p>
        )}
      </div>
    </section>
  );
}
