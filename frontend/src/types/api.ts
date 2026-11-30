export interface ApiErrorDetail {
  code: string;
  message: string;
  details?: Record<string, string[]> | string[] | null;
}

export interface ApiErrorResponse {
  error: ApiErrorDetail;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface HealthResponse {
  status: string;
  service: string;
  version: string;
}
