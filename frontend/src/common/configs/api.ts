import { env } from "@/common/utils/env";

export const API_BASE_URL = env.API_BASE_URL || "http://localhost:8000";

export const API_CONFIG = {
  BASE_URL: API_BASE_URL,
  TIMEOUT: 30_000,
} as const;
