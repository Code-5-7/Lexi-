import { apiClient } from "./client";
import { healthResponseSchema } from "@/lib/validations/health";
import type { HealthResponse } from "@/types/api";

export async function fetchApiHealth(): Promise<HealthResponse> {
  const response = await apiClient.get<HealthResponse>("/health/");
  return healthResponseSchema.parse(response.data);
}
