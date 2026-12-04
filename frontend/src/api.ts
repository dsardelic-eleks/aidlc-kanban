import type {
  ApiErrorPayload,
  Board,
  Unit,
  UnitCreate,
  UnitHistory,
} from "./types";

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "").replace(/\/$/, "");
const REQUEST_TIMEOUT_MS = 2000;
const MAX_READ_ATTEMPTS = 3;

export class ApiError extends Error {
  readonly status: number;
  readonly code?: string;

  constructor(message: string, status: number, code?: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  retryRead = false,
): Promise<T> {
  const maxAttempts = retryRead ? MAX_READ_ATTEMPTS : 1;
  let lastError: unknown;

  for (let attempt = 1; attempt <= maxAttempts; attempt += 1) {
    const controller = new AbortController();
    const timeout = window.setTimeout(
      () => controller.abort(new DOMException("Request timed out", "TimeoutError")),
      REQUEST_TIMEOUT_MS,
    );

    try {
      const response = await fetch(`${API_BASE_URL}${path}`, {
        ...options,
        signal: controller.signal,
        headers: {
          ...(options.body ? { "Content-Type": "application/json" } : {}),
          ...options.headers,
        },
      });

      if (!response.ok) {
        const payload = (await response.json().catch(() => ({}))) as ApiErrorPayload;
        const error = new ApiError(
          payload.message ?? `Request failed with status ${response.status}.`,
          response.status,
          payload.code,
        );
        if (!(retryRead && response.status === 503 && attempt < maxAttempts)) {
          throw error;
        }
        lastError = error;
        continue;
      }

      if (response.status === 204) {
        return undefined as T;
      }
      return (await response.json()) as T;
    } catch (error) {
      lastError = error;
      const isRetryableReadFailure =
        retryRead &&
        attempt < maxAttempts &&
        (error instanceof ApiError
          ? error.status === 503
          : error instanceof DOMException &&
            (error.name === "AbortError" || error.name === "TimeoutError"));
      if (!isRetryableReadFailure) {
        if (error instanceof ApiError) {
          throw error;
        }
        if (
          error instanceof DOMException &&
          (error.name === "AbortError" || error.name === "TimeoutError")
        ) {
          throw new ApiError("The API request timed out. Please try again.", 0);
        }
        throw error;
      }
    } finally {
      window.clearTimeout(timeout);
    }
  }

  if (lastError instanceof Error) {
    throw lastError;
  }
  throw new ApiError("The API could not be reached. Please try again.", 0);
}

export const api = {
  getBoard: () => request<Board>("/api/board", {}, true),
  listUnits: () => request<Unit[]>("/api/units", {}, true),
  createUnit: (unit: UnitCreate) =>
    request<Unit>("/api/units", {
      method: "POST",
      body: JSON.stringify(unit),
    }),
  deleteUnit: (unitId: string) =>
    request<void>(`/api/units/${encodeURIComponent(unitId)}`, {
      method: "DELETE",
    }),
  transitionUnit: (unitId: string, toStage: string) =>
    request<Unit>(
      `/api/units/${encodeURIComponent(unitId)}/transitions`,
      {
        method: "POST",
        body: JSON.stringify({ toStage }),
      },
    ),
  decideApproval: (
    unitId: string,
    decision: "Approve" | "Reject",
    feedback?: string,
  ) =>
    request<Unit>(
      `/api/units/${encodeURIComponent(unitId)}/approvals`,
      {
        method: "POST",
        body: JSON.stringify({
          decision,
          ...(feedback ? { feedback } : {}),
        }),
      },
    ),
  getHistory: (unitId: string) =>
    request<UnitHistory>(
      `/api/units/${encodeURIComponent(unitId)}/history`,
      {},
      true,
    ),
};
