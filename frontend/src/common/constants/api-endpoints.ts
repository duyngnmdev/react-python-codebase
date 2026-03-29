import { API_BASE_URL } from "@/common/configs/api";

export const API_ENDPOINTS = {
  HEALTH: `${API_BASE_URL}/api/v1/health`,
  LLM_GENERATE: `${API_BASE_URL}/api/v1/llm/generate`,
} as const;
