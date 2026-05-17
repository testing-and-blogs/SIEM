import Link from "next/link";

import {
  createEnvironmentAction,
  deleteEnvironmentAction,
  updateEnvironmentAction
} from "../../actions/management";
import { AppShell } from "../../../components/app-shell";
import { Environment, getApplication, getApplicationEnvironments } from "../../../lib/api";

type ApplicationDetailPageProps = {
  params: { id: string };
  searchParams?: {
    message?: string;
    error?: string;
  };
};

function decode(value: string | undefined): string | null {
  if (!value) {
    return null;
  }
  return decodeURIComponent(value);
}

function EnvironmentRows({
  items,
  applicationId
}: {
  items: Environment[];
  applicationId: string;
}) {
  if (items.length === 0) {
    return <div className="empty">No environments defined yet for this application.</div>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Status</th>
            <th>Retention Override</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {items.map((env) => (
            <tr key={env.id}>
              <td>{env.name}</td>
              <td>
                <span className="pill">{env.status}</span>
              </td>
              <td>{env.retention_override ?? "-"}</td>
              <td>
                <form action={updateEnvironmentAction} className="inline-form">
                  <input type="hidden" name="application_id" value={applicationId} />
                  <input type="hidden" name="environment_id" value={env.id} />
                  <select name="status" defaultValue={env.status}>
                    <option value="active">active</option>
                    <option value="inactive">inactive</option>
                  </select>
                  <input
                    name="retention_override"
                    defaultValue={env.retention_override ?? ""}
                    placeholder="14d"
                  />
                  <button type="submit">Save</button>
                </form>
                <form action={deleteEnvironmentAction}>
                  <input type="hidden" name="application_id" value={applicationId} />
                  <input type="hidden" name="environment_id" value={env.id} />
                  <button type="submit" className="link-btn danger">
                    Delete
                  </button>
                </form>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function ApplicationDetailPage({
  params,
  searchParams
}: ApplicationDetailPageProps) {
  const message = decode(searchParams?.message);
  const actionError = decode(searchParams?.error);

  const application = await getApplication(params.id);
  const environments = await getApplicationEnvironments(params.id);

  return (
    <AppShell
      title={`Application: ${application.name}`}
      subtitle={`Slug: ${application.slug} • Owner: ${application.owner ?? "-"}`}
    >
      <p className="hint">
        <Link href="/applications">Back to applications</Link>
      </p>

      <section className="card">
        <h2>Create environment</h2>
        <form action={createEnvironmentAction} className="form-grid">
          <input type="hidden" name="application_id" value={application.id} />
          <label>
            Name
            <input name="name" required placeholder="dev" />
          </label>
          <label>
            Status
            <select name="status" defaultValue="active">
              <option value="active">active</option>
              <option value="inactive">inactive</option>
            </select>
          </label>
          <label>
            Retention Override
            <input name="retention_override" placeholder="30d" />
          </label>
          <button type="submit">Create</button>
        </form>
      </section>

      {message ? <div className="banner ok">{message}</div> : null}
      {actionError ? <div className="banner err">{actionError}</div> : null}

      <h2>Environments</h2>
      <EnvironmentRows items={environments.items} applicationId={application.id} />
    </AppShell>
  );
}
