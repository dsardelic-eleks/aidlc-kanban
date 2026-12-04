import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import App from "../App";
import type { Board, Unit } from "../types";

const phaseData = [
  {
    name: "Inception",
    stages: [
      "Intent Capture",
      "Scope Definition",
      "Requirements Analysis",
      "Domain Design",
      "Units Generation",
      "Contract Design",
    ],
  },
  { name: "Construction", stages: ["Code Generation", "Build and Test"] },
  {
    name: "Operations",
    stages: ["Deployment Execution", "Observability", "Feedback"],
  },
];

function seededUnit(
  id: string,
  stage: string,
  overrides: Partial<Unit> = {},
): Unit {
  return {
    id,
    title: `Kanban work ${id}`,
    type: "Feature",
    assignee: "Alex",
    currentStage: stage,
    approvalStatus: "Normal",
    ...overrides,
  };
}

const seededBoard: Board = {
  phases: phaseData,
  units: [
    seededUnit("seed-001", "Intent Capture"),
    seededUnit("seed-002", "Scope Definition", {
      approvalStatus: "Awaiting Approval",
    }),
    seededUnit("seed-003", "Requirements Analysis"),
    seededUnit("seed-004", "Domain Design", {
      approvalStatus: "Changes Requested",
    }),
    seededUnit("seed-005", "Units Generation"),
    seededUnit("seed-006", "Contract Design"),
    seededUnit("seed-007", "Code Generation"),
    seededUnit("seed-008", "Build and Test"),
    seededUnit("seed-009", "Deployment Execution"),
    seededUnit("seed-010", "Observability"),
    seededUnit("seed-011", "Feedback"),
    seededUnit("seed-012", "Code Generation", {
      type: "Bug",
      title: "Short-path bug fix",
      assignee: "Morgan",
    }),
  ],
};

let units: Unit[];
let fetchMock: ReturnType<typeof vi.fn>;

function jsonResponse(data: unknown, status = 200): Response {
  return new Response(status === 204 ? null : JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function handleRequest(input: RequestInfo | URL, init?: RequestInit): Response {
  const url = new URL(String(input), "http://localhost");
  const path = url.pathname;
  const method = init?.method ?? "GET";
  if (path === "/api/board" && method === "GET") {
    return jsonResponse({ phases: phaseData, units });
  }
  if (path === "/api/units" && method === "POST") {
    const body = JSON.parse(String(init?.body)) as {
      title: string;
      type: Unit["type"];
      assignee: Unit["assignee"];
      initialStage: string;
    };
    const created = seededUnit("created-001", body.initialStage, {
      title: body.title,
      type: body.type,
      assignee: body.assignee,
    });
    units = [...units, created];
    return jsonResponse(created, 201);
  }
  const unitRoute = path.match(/^\/api\/units\/([^/]+)(?:\/(.*))?$/);
  if (unitRoute) {
    const [, id, action] = unitRoute;
    const existing = units.find((unit) => unit.id === id);
    if (!existing) {
      return jsonResponse({ code: "NOT_FOUND", message: "Unit not found." }, 404);
    }
    if (!action && method === "DELETE") {
      units = units.filter((unit) => unit.id !== id);
      return jsonResponse(undefined, 204);
    }
    if (action === "transitions" && method === "POST") {
      const { toStage } = JSON.parse(String(init?.body)) as { toStage: string };
      if (toStage === "Feedback") {
        return jsonResponse(
          { code: "CONFLICT", message: "The proposed transition is not allowed." },
          409,
        );
      }
      const moved = { ...existing, currentStage: toStage };
      units = units.map((unit) => (unit.id === id ? moved : unit));
      return jsonResponse(moved);
    }
    if (action === "approvals" && method === "POST") {
      const { decision } = JSON.parse(String(init?.body)) as {
        decision: "Approve" | "Reject";
      };
      const updated: Unit = {
        ...existing,
        currentStage:
          decision === "Approve" ? "Requirements Analysis" : existing.currentStage,
        approvalStatus: decision === "Approve" ? "Approved" : "Changes Requested",
      };
      units = units.map((unit) => (unit.id === id ? updated : unit));
      return jsonResponse(updated);
    }
    if (action === "history" && method === "GET") {
      return jsonResponse({ unitId: id, entries: [] });
    }
  }
  return jsonResponse({ code: "NOT_FOUND", message: "Not found." }, 404);
}

beforeEach(() => {
  units = structuredClone(seededBoard.units);
  fetchMock = vi.fn((input: RequestInfo | URL, init?: RequestInit) =>
    Promise.resolve(handleRequest(input, init)),
  );
  vi.stubGlobal("fetch", fetchMock);
});

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

async function renderLoadedBoard() {
  render(<App />);
  await screen.findByTestId("lifecycle-board");
}

describe("Kanban board", () => {
  it("renders three phases, stage columns, card fields, and all 12 seeded units", async () => {
    await renderLoadedBoard();

    expect(screen.getByTestId("phase-inception")).toBeInTheDocument();
    expect(screen.getByTestId("phase-construction")).toBeInTheDocument();
    expect(screen.getByTestId("phase-operations")).toBeInTheDocument();
    expect(screen.getByTestId("stage-column-requirements-analysis")).toBeInTheDocument();
    expect(screen.getByTestId("stage-column-build-and-test")).toBeInTheDocument();
    expect(screen.getByTestId("stage-column-feedback")).toBeInTheDocument();
    expect(screen.getAllByTestId(/^unit-card-seed-/)).toHaveLength(12);

    const card = screen.getByTestId("unit-card-seed-012");
    expect(within(card).getByText("Short-path bug fix")).toBeInTheDocument();
    expect(within(card).getByText("Bug")).toBeInTheDocument();
    expect(within(card).getByText("Morgan")).toBeInTheDocument();
    expect(within(card).getByText("Code Generation")).toBeInTheDocument();
    expect(within(card).getByText("Normal")).toBeInTheDocument();
    expect(screen.getByText("Awaiting Approval")).toBeInTheDocument();
    expect(screen.getByText("Changes Requested")).toBeInTheDocument();
  });

  it("creates a unit using the selected type-specific initial stage", async () => {
    const user = userEvent.setup();
    await renderLoadedBoard();

    await user.type(screen.getByTestId("unit-title-input"), "New review workflow");
    await user.selectOptions(screen.getByTestId("unit-type-select"), "Bug");
    expect(screen.getByTestId("unit-initial-stage-select")).toHaveValue(
      "Scope Definition",
    );
    await user.selectOptions(screen.getByTestId("unit-assignee-select"), "Priya");
    await user.click(screen.getByTestId("unit-create-button"));

    expect(await screen.findByText("New review workflow")).toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/units"),
      expect.objectContaining({ method: "POST" }),
    );
    expect(screen.getByTestId("board-unit-count")).toHaveTextContent("13 units");
  });

  it("deletes a unit only after the API confirms success", async () => {
    const user = userEvent.setup();
    await renderLoadedBoard();
    const card = screen.getByTestId("unit-card-seed-001");

    await user.click(within(card).getByTestId("unit-delete-button"));

    await waitFor(() => {
      expect(screen.queryByTestId("unit-card-seed-001")).not.toBeInTheDocument();
    });
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/units/seed-001"),
      expect.objectContaining({ method: "DELETE" }),
    );
  });

  it("loads and displays unit history on demand", async () => {
    const user = userEvent.setup();
    await renderLoadedBoard();
    const card = screen.getByTestId("unit-card-seed-001");

    await user.click(within(card).getByTestId("unit-history-button"));

    expect(await within(card).findByTestId("unit-history")).toHaveTextContent(
      "No history yet.",
    );
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/units/seed-001/history"),
      expect.objectContaining({ signal: expect.any(AbortSignal) }),
    );
  });

  it("calls the transition endpoint for a valid drag and updates the stage", async () => {
    await renderLoadedBoard();
    const card = screen.getByTestId("unit-card-seed-003");
    const destination = screen.getByTestId("stage-column-domain-design");
    const dataTransfer = {
      setData: vi.fn(),
      getData: vi.fn(() => "seed-003"),
      effectAllowed: "move",
    };

    fireEvent.dragStart(card, { dataTransfer });
    fireEvent.drop(destination, { dataTransfer });

    await waitFor(() => {
      const updatedCard = screen.getByTestId("unit-card-seed-003");
      expect(updatedCard).toHaveTextContent("Domain Design");
      expect(updatedCard.closest('[data-testid="stage-column-domain-design"]'))
        .not.toBeNull();
    });
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/units/seed-003/transitions"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("keeps a unit in place and shows the backend error for an invalid move", async () => {
    await renderLoadedBoard();
    const sourceCard = screen.getByTestId("unit-card-seed-003");
    const originalColumn = sourceCard.parentElement;
    const destination = screen.getByTestId("stage-column-feedback");
    const dataTransfer = {
      setData: vi.fn(),
      getData: vi.fn(() => "seed-003"),
      effectAllowed: "move",
    };

    fireEvent.dragStart(sourceCard, { dataTransfer });
    fireEvent.drop(destination, { dataTransfer });

    expect(await screen.findByTestId("api-error")).toHaveTextContent(
      "The proposed transition is not allowed.",
    );
    expect(screen.getByTestId("unit-card-seed-003").parentElement).toBe(originalColumn);
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/units/seed-003/transitions"),
      expect.objectContaining({ method: "POST" }),
    );
  });

  it("approves a gated unit and displays the returned approval state", async () => {
    const user = userEvent.setup();
    await renderLoadedBoard();
    const card = screen.getByTestId("unit-card-seed-002");

    await user.click(within(card).getByTestId("unit-approve-button"));

    expect(await screen.findByText("Approved “Kanban work seed-002”."))
      .toBeInTheDocument();
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/units/seed-002/approvals"),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({ decision: "Approve" }),
      }),
    );
  });

  it("requires rejection feedback and shows requested changes after rejection", async () => {
    const user = userEvent.setup();
    await renderLoadedBoard();
    const card = screen.getByTestId("unit-card-seed-002");
    const reject = within(card).getByTestId("unit-reject-button");

    expect(reject).toBeDisabled();
    await user.type(
      within(card).getByTestId("unit-rejection-feedback"),
      "Clarify the review scope.",
    );
    expect(reject).toBeEnabled();
    await user.click(reject);

    await waitFor(() => {
      expect(within(screen.getByTestId("unit-card-seed-002"))
        .getByText("Changes Requested")).toBeInTheDocument();
    });
    expect(screen.getByTestId("operation-notice")).toHaveTextContent(
      "Changes requested for “Kanban work seed-002”.",
    );
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining("/api/units/seed-002/approvals"),
      expect.objectContaining({
        method: "POST",
        body: JSON.stringify({
          decision: "Reject",
          feedback: "Clarify the review scope.",
        }),
      }),
    );
  });

  it("renders loading, empty, and API error states", async () => {
    let finishFetch: ((response: Response) => void) | undefined;
    vi.stubGlobal(
      "fetch",
      vi.fn(
        () =>
          new Promise<Response>((resolve) => {
            finishFetch = resolve;
          }),
      ),
    );
    const { unmount } = render(<App />);
    expect(screen.getByTestId("board-loading")).toBeInTheDocument();
    finishFetch?.(jsonResponse({ phases: phaseData, units: [] }));
    expect(await screen.findByTestId("board-empty")).toBeInTheDocument();
    unmount();

    vi.stubGlobal(
      "fetch",
      vi.fn(() =>
        Promise.resolve(
          jsonResponse({ code: "STORE_UNAVAILABLE", message: "API is offline." }, 503),
        ),
      ),
    );
    render(<App />);
    expect(await screen.findByTestId("api-error")).toHaveTextContent("API is offline.");
    expect(screen.getByTestId("board-retry-button")).toBeInTheDocument();
    expect(screen.queryByTestId("board-empty")).not.toBeInTheDocument();
  });
});
