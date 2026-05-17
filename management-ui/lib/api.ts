import "server-only";

import { getAccessToken } from "./session";

const internalBase = process.env.MANAGEMENT_API_INTERNAL_URL ?? "http://management-api:8080/api";

export type PagedResponse<T> = {
  page: number;
  page_size: number;
  total: number;
  items: T[];
};

export type Application = {
  id: string;
  slug: string;
  name: string;
  owner: string | null;
  status: string;
  created_at: string;
  updated_at: string;
};

export type Environment = {
  id: string;
  application_id: string;
  name: string;
  status: string;
  retention_override: string | null;
  created_at: string;
  updated_at: string;
};

export type AuditEvent = {
  id: string;
  actor: string;
  action: string;
  resource_type: string;
  resource_id: string | null;
  created_at: string;
};

export type RuntimeSetting = {
  id: string;
  key: string;
  value: unknown;
  description: string | null;
};

export type RuntimeSettingsResponse = {
  items: RuntimeSetting[];
};

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

type RequestOptions = {
  method?: "GET" | "POST" | "PATCH" | "DELETE";
  body?: unknown;
  tokenOverride?: string | null;
};

async function apiRequest<T>(path: string, options?: RequestOptions): Promise<T> {
  const method = options?.method ?? "GET";
  const token = options?.tokenOverride !== undefined ? options.tokenOverride : getAccessToken();

  const headers: HeadersInit = {};
  if (method !== "GET") {
    headers["Content-Type"] = "application/json";
  }
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${internalBase}${path}`, {
    method,
    headers,
    cache: "no-store",
    body: options?.body ? JSON.stringify(options.body) : undefined
  });

  if (!response.ok) {
    let message = `API request failed (${response.status})`;
    try {
      const data = (await response.json()) as { error?: { message?: string }; detail?: string };
      message = data?.error?.message ?? data?.detail ?? message;
    } catch {
      // ignore parse errors for non-json responses
    }
    throw new ApiError(message, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export async function verifyAccessToken(token: string): Promise<void> {
  await apiRequest("/me", { tokenOverride: token });
}

export async function getApplications(): Promise<PagedResponse<Application>> {
  return apiRequest<PagedResponse<Application>>("/applications?page=1&page_size=50");
}

export async function getApplication(applicationId: string): Promise<Application> {
  return apiRequest<Application>(`/applications/${applicationId}`);
}

export async function createApplication(payload: {
  slug: string;
  name: string;
  owner?: string | null;
  status?: string;
}): Promise<Application> {
  return apiRequest<Application>("/applications", { method: "POST", body: payload });
}

export async function deleteApplication(applicationId: string): Promise<void> {
  await apiRequest<void>(`/applications/${applicationId}`, { method: "DELETE" });
}

export async function getApplicationEnvironments(applicationId: string): Promise<PagedResponse<Environment>> {
  return apiRequest<PagedResponse<Environment>>(
    `/applications/${applicationId}/environments?page=1&page_size=100`
  );
}

export async function createEnvironment(
  applicationId: string,
  payload: { name: string; status?: string; retention_override?: string | null }
): Promise<Environment> {
  return apiRequest<Environment>(`/applications/${applicationId}/environments`, {
    method: "POST",
    body: payload
  });
}

export async function updateEnvironment(
  environmentId: string,
  payload: { name?: string; status?: string; retention_override?: string | null }
): Promise<Environment> {
  return apiRequest<Environment>(`/environments/${environmentId}`, {
    method: "PATCH",
    body: payload
  });
}

export async function deleteEnvironment(environmentId: string): Promise<void> {
  await apiRequest<void>(`/environments/${environmentId}`, { method: "DELETE" });
}

export async function getAuditEvents(): Promise<PagedResponse<AuditEvent>> {
  return apiRequest<PagedResponse<AuditEvent>>("/audit-events?page=1&page_size=100");
}

export async function getRuntimeSettings(): Promise<RuntimeSettingsResponse> {
  return apiRequest<RuntimeSettingsResponse>("/runtime-settings");
}

export async function patchRuntimeSettings(
  items: Array<{ key: string; value: unknown; description?: string | null }>
): Promise<RuntimeSettingsResponse> {
  return apiRequest<RuntimeSettingsResponse>("/runtime-settings", {
    method: "PATCH",
    body: { items }
  });
}
