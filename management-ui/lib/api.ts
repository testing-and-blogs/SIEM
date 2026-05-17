const internalBase = process.env.MANAGEMENT_API_INTERNAL_URL ?? "http://management-api:8080/api";
const publicBase = process.env.NEXT_PUBLIC_MANAGEMENT_API_BASE_URL ?? "/api";

export type PagedResponse<T> = {
  page: number;
  page_size: number;
  total: number;
  items: T[];
};

type FetchOptions = {
  usePublicBase?: boolean;
};

async function apiGet<T>(path: string, options?: FetchOptions): Promise<T> {
  const base = options?.usePublicBase ? publicBase : internalBase;
  const response = await fetch(`${base}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`API request failed (${response.status}) for ${path}`);
  }
  return (await response.json()) as T;
}

export type Application = {
  id: string;
  slug: string;
  name: string;
  owner: string | null;
  status: string;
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

export type RuntimeSettingsResponse = {
  items: Array<{
    id: string;
    key: string;
    value: unknown;
    description: string | null;
  }>;
};

export async function getApplications(): Promise<PagedResponse<Application>> {
  return apiGet<PagedResponse<Application>>("/applications?page=1&page_size=20");
}

export async function getAuditEvents(): Promise<PagedResponse<AuditEvent>> {
  return apiGet<PagedResponse<AuditEvent>>("/audit-events?page=1&page_size=20");
}

export async function getRuntimeSettings(): Promise<RuntimeSettingsResponse> {
  return apiGet<RuntimeSettingsResponse>("/runtime-settings");
}
