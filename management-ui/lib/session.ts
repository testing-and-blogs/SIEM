import "server-only";

import { cookies } from "next/headers";

export const AUTH_COOKIE_NAME = "siem_access_token";

export function getAccessToken(): string | null {
  const token = cookies().get(AUTH_COOKIE_NAME)?.value ?? null;
  return token && token.trim().length > 0 ? token : null;
}

export function clearAccessToken(): void {
  cookies().delete(AUTH_COOKIE_NAME);
}

export function setAccessToken(token: string): void {
  cookies().set({
    name: AUTH_COOKIE_NAME,
    value: token,
    httpOnly: true,
    secure: process.env.NODE_ENV === "production",
    sameSite: "lax",
    path: "/"
  });
}

export function decodeJwtPayload(token: string): Record<string, unknown> | null {
  const parts = token.split(".");
  if (parts.length < 2) {
    return null;
  }
  try {
    const payload = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const normalized = payload.padEnd(payload.length + ((4 - (payload.length % 4)) % 4), "=");
    const decoded = Buffer.from(normalized, "base64").toString("utf-8");
    return JSON.parse(decoded) as Record<string, unknown>;
  } catch {
    return null;
  }
}

export function getSessionDisplayUser(): string {
  const token = getAccessToken();
  if (!token) {
    return "anonymous";
  }
  const payload = decodeJwtPayload(token);
  const username = payload?.preferred_username;
  if (typeof username === "string" && username.trim().length > 0) {
    return username;
  }
  const email = payload?.email;
  if (typeof email === "string" && email.trim().length > 0) {
    return email;
  }
  return "authenticated-user";
}
