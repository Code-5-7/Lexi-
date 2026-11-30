import axios, { AxiosError, InternalAxiosRequestConfig } from "axios";
import type { ApiErrorResponse } from "@/types/api";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

export class ApiClientError extends Error {
  public readonly statusCode: number | null;
  public readonly code: string;
  public readonly details?: Record<string, string[]> | string[] | null;

  constructor(
    message: string,
    statusCode: number | null = null,
    code = "api_error",
    details?: Record<string, string[]> | string[] | null
  ) {
    super(message);
    this.name = "ApiClientError";
    this.statusCode = statusCode;
    this.code = code;
    this.details = details;
  }
}

function getCookie(name: string): string | null {
  if (typeof document === "undefined") {
    return null;
  }
  const match = document.cookie
    .split("; ")
    .find((row) => row.startsWith(`${name}=`));
  return match ? decodeURIComponent(match.split("=")[1]) : null;
}

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  withCredentials: true,
  headers: {
    "Content-Type": "application/json",
    Accept: "application/json",
  },
});

apiClient.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const method = config.method?.toLowerCase();
  if (method && ["post", "put", "patch", "delete"].includes(method)) {
    const csrfToken = getCookie("csrftoken");
    if (csrfToken) {
      config.headers["X-CSRFToken"] = csrfToken;
    }
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiErrorResponse>) => {
    if (error.response) {
      const apiError = error.response.data?.error;
      return Promise.reject(
        new ApiClientError(
          apiError?.message || "An unexpected server error occurred.",
          error.response.status,
          apiError?.code || "server_error",
          apiError?.details ?? null
        )
      );
    }

    if (error.request) {
      return Promise.reject(
        new ApiClientError(
          "Unable to reach the LexiBridge API. Please check your connection.",
          null,
          "network_error"
        )
      );
    }

    return Promise.reject(
      new ApiClientError(error.message || "Request configuration failed.")
    );
  }
);
