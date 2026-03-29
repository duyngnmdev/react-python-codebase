import { API_ENDPOINTS } from "@/constants";
import { apiRequest } from "@/common/utils/api-client";

type GenerateResponse = { text: string };

export async function generateText(prompt: string) {
  return apiRequest<GenerateResponse>(API_ENDPOINTS.LLM_GENERATE, {
    method: "POST",
    body: { prompt },
  });
}

