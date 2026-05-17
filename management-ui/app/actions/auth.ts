"use server";

import { redirect } from "next/navigation";

import { setAccessToken, clearAccessToken } from "../../lib/session";
import { verifyAccessToken } from "../../lib/api";

function resolveSafePath(candidate: string | null): string {
  if (!candidate || !candidate.startsWith("/")) {
    return "/";
  }
  if (candidate.startsWith("//")) {
    return "/";
  }
  return candidate;
}

export async function loginAction(formData: FormData): Promise<void> {
  const tokenRaw = formData.get("access_token");
  const nextRaw = formData.get("next");

  const token = typeof tokenRaw === "string" ? tokenRaw.trim() : "";
  const nextPath = resolveSafePath(typeof nextRaw === "string" ? nextRaw : "/");

  if (!token) {
    redirect(`/login?error=missing_token&next=${encodeURIComponent(nextPath)}`);
  }

  try {
    await verifyAccessToken(token);
  } catch {
    redirect(`/login?error=invalid_token&next=${encodeURIComponent(nextPath)}`);
  }

  setAccessToken(token);
  redirect(nextPath);
}

export async function logoutAction(): Promise<void> {
  clearAccessToken();
  redirect("/login?message=signed_out");
}
