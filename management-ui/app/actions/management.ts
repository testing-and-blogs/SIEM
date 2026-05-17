"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

import {
  ApiError,
  createApplication,
  createEnvironment,
  deleteApplication,
  deleteEnvironment,
  patchRuntimeSettings,
  updateEnvironment
} from "../../lib/api";

function errorQuery(err: unknown): string {
  if (err instanceof ApiError) {
    return encodeURIComponent(err.message);
  }
  if (err instanceof Error) {
    return encodeURIComponent(err.message);
  }
  return encodeURIComponent("Unexpected error");
}

function normalizeOptional(value: FormDataEntryValue | null): string | null {
  if (typeof value !== "string") {
    return null;
  }
  const trimmed = value.trim();
  return trimmed.length > 0 ? trimmed : null;
}

function parseValueInput(raw: string): unknown {
  const trimmed = raw.trim();
  if (trimmed.length === 0) {
    return "";
  }
  try {
    return JSON.parse(trimmed);
  } catch {
    return trimmed;
  }
}

export async function createApplicationAction(formData: FormData): Promise<void> {
  const slug = normalizeOptional(formData.get("slug"));
  const name = normalizeOptional(formData.get("name"));
  const owner = normalizeOptional(formData.get("owner"));
  const status = normalizeOptional(formData.get("status")) ?? "active";

  if (!slug || !name) {
    redirect("/applications?error=slug_and_name_are_required");
  }

  try {
    const app = await createApplication({
      slug,
      name,
      owner,
      status
    });
    revalidatePath("/applications");
    redirect(`/applications/${app.id}?message=application_created`);
  } catch (err) {
    redirect(`/applications?error=${errorQuery(err)}`);
  }
}

export async function deleteApplicationAction(formData: FormData): Promise<void> {
  const applicationId = normalizeOptional(formData.get("application_id"));
  if (!applicationId) {
    redirect("/applications?error=application_id_required");
  }

  try {
    await deleteApplication(applicationId);
    revalidatePath("/applications");
    redirect("/applications?message=application_deleted");
  } catch (err) {
    redirect(`/applications?error=${errorQuery(err)}`);
  }
}

export async function createEnvironmentAction(formData: FormData): Promise<void> {
  const applicationId = normalizeOptional(formData.get("application_id"));
  const name = normalizeOptional(formData.get("name"));
  const status = normalizeOptional(formData.get("status")) ?? "active";
  const retentionOverride = normalizeOptional(formData.get("retention_override"));

  if (!applicationId || !name) {
    redirect("/applications?error=application_id_and_environment_name_required");
  }

  try {
    await createEnvironment(applicationId, {
      name,
      status,
      retention_override: retentionOverride
    });
    revalidatePath(`/applications/${applicationId}`);
    redirect(`/applications/${applicationId}?message=environment_created`);
  } catch (err) {
    redirect(`/applications/${applicationId}?error=${errorQuery(err)}`);
  }
}

export async function updateEnvironmentAction(formData: FormData): Promise<void> {
  const applicationId = normalizeOptional(formData.get("application_id"));
  const environmentId = normalizeOptional(formData.get("environment_id"));
  const status = normalizeOptional(formData.get("status"));
  const retentionOverride = normalizeOptional(formData.get("retention_override"));

  if (!applicationId || !environmentId) {
    redirect("/applications?error=application_and_environment_id_required");
  }

  try {
    await updateEnvironment(environmentId, {
      status: status ?? undefined,
      retention_override: retentionOverride
    });
    revalidatePath(`/applications/${applicationId}`);
    redirect(`/applications/${applicationId}?message=environment_updated`);
  } catch (err) {
    redirect(`/applications/${applicationId}?error=${errorQuery(err)}`);
  }
}

export async function deleteEnvironmentAction(formData: FormData): Promise<void> {
  const applicationId = normalizeOptional(formData.get("application_id"));
  const environmentId = normalizeOptional(formData.get("environment_id"));

  if (!applicationId || !environmentId) {
    redirect("/applications?error=application_and_environment_id_required");
  }

  try {
    await deleteEnvironment(environmentId);
    revalidatePath(`/applications/${applicationId}`);
    redirect(`/applications/${applicationId}?message=environment_deleted`);
  } catch (err) {
    redirect(`/applications/${applicationId}?error=${errorQuery(err)}`);
  }
}

export async function patchRuntimeSettingsAction(formData: FormData): Promise<void> {
  const key = normalizeOptional(formData.get("key"));
  const valueRaw = normalizeOptional(formData.get("value")) ?? "";
  const description = normalizeOptional(formData.get("description"));

  if (!key) {
    redirect("/settings?error=setting_key_required");
  }

  try {
    await patchRuntimeSettings([
      {
        key,
        value: parseValueInput(valueRaw),
        description
      }
    ]);
    revalidatePath("/settings");
    redirect("/settings?message=runtime_setting_updated");
  } catch (err) {
    redirect(`/settings?error=${errorQuery(err)}`);
  }
}
