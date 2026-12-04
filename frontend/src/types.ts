export const UNIT_TYPES = [
  "Feature",
  "Bug",
  "Refactoring",
  "Technical Task",
] as const;

export const ASSIGNEES = ["Alex", "Morgan", "Priya", "Sam"] as const;

export type UnitType = (typeof UNIT_TYPES)[number];
export type Assignee = (typeof ASSIGNEES)[number];
export type ApprovalStatus =
  | "Normal"
  | "Awaiting Approval"
  | "Approved"
  | "Changes Requested";

export interface Unit {
  id: string;
  title: string;
  type: UnitType;
  assignee: Assignee;
  currentStage: string;
  approvalStatus: ApprovalStatus;
}

export interface BoardPhase {
  name: "Inception" | "Construction" | "Operations" | string;
  stages: string[];
}

export interface Board {
  phases: BoardPhase[];
  units: Unit[];
}

export interface UnitCreate {
  title: string;
  type: UnitType;
  assignee: Assignee;
  initialStage: string;
}

export interface HistoryEntry {
  id: string;
  type: "Move" | "Approve" | "Reject";
  fromStage: string;
  toStage: string;
  recordedAt: string;
  feedback?: string | null;
}

export interface UnitHistory {
  unitId: string;
  entries: HistoryEntry[];
}

export interface ApiErrorPayload {
  code?: string;
  message?: string;
  details?: Array<{ field: string; reason: string }>;
}
