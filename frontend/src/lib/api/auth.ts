import { apiClient } from "./client";
import type { AuthUser } from "@/types/auth";
import type { LoginFormValues, RegisterFormValues } from "@/lib/validations/auth";

export async function ensureCsrfCookie(): Promise<void> {
  await apiClient.get("/auth/csrf/");
}

export async function registerUser(
  payload: RegisterFormValues
): Promise<AuthUser> {
  await ensureCsrfCookie();
  const response = await apiClient.post<{ user: AuthUser }>("/auth/register/", {
    ...payload,
    email: payload.email ? payload.email : null,
  });
  return response.data.user;
}

export async function loginUser(payload: LoginFormValues): Promise<AuthUser> {
  await ensureCsrfCookie();
  const response = await apiClient.post<{ user: AuthUser }>(
    "/auth/login/",
    payload
  );
  return response.data.user;
}

export async function logoutUser(): Promise<void> {
  await ensureCsrfCookie();
  await apiClient.post("/auth/logout/");
}

export async function fetchCurrentUser(): Promise<AuthUser> {
  const response = await apiClient.get<AuthUser>("/users/me/");
  return response.data;
}
