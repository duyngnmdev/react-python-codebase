export type ApiErrorPayload = {
  message: string;
  code?: string;
  status?: number;
  details?: unknown;
};

export class ApiError extends Error {
  code?: string;
  status?: number;
  details?: unknown;

  constructor(payload: ApiErrorPayload) {
    super(payload.message);
    this.name = "ApiError";
    this.code = payload.code;
    this.status = payload.status;
    this.details = payload.details;
  }
}

