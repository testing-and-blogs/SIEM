import Link from "next/link";

import { createApplicationAction, deleteApplicationAction } from "../actions/management";
import { AppShell } from "../../components/app-shell";
import { Application, getApplications } from "../../lib/api";

type ApplicationsPageProps = {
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

function ApplicationsTable({ items }: { items: Application[] }) {
  if (items.length === 0) {
    return <div className="empty">No applications registered yet.</div>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Slug</th>
            <th>Owner</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td>
                <Link href={`/applications/${item.id}`}>{item.name}</Link>
              </td>
              <td>{item.slug}</td>
              <td>{item.owner ?? "-"}</td>
              <td>
                <span className="pill">{item.status}</span>
              </td>
              <td>
                <div className="row-actions">
                  <Link href={`/applications/${item.id}`}>Manage</Link>
                  <form action={deleteApplicationAction}>
                    <input type="hidden" name="application_id" value={item.id} />
                    <button type="submit" className="link-btn danger">
                      Delete
                    </button>
                  </form>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function ApplicationsPage({ searchParams }: ApplicationsPageProps) {
  let data: { total: number; items: Application[] } | null = null;
  let fetchError: string | null = null;
  const message = decode(searchParams?.message);
  const actionError = decode(searchParams?.error);

  try {
    data = await getApplications();
  } catch (err) {
    fetchError = err instanceof Error ? err.message : "Failed to fetch applications";
  }

  return (
    <AppShell title="Applications" subtitle="Application catalog from Management API">
      <section className="card">
        <h2>Create application</h2>
        <form action={createApplicationAction} className="form-grid">
          <label>
            Name
            <input name="name" required placeholder="HRMS" />
          </label>
          <label>
            Slug
            <input name="slug" required placeholder="hrms" />
          </label>
          <label>
            Owner
            <input name="owner" placeholder="ops-team" />
          </label>
          <label>
            Status
            <select name="status" defaultValue="active">
              <option value="active">active</option>
              <option value="inactive">inactive</option>
            </select>
          </label>
          <button type="submit">Create</button>
        </form>
      </section>

      {message ? <div className="banner ok">{message}</div> : null}
      {actionError ? <div className="banner err">{actionError}</div> : null}
      {fetchError ? (
        <div className="empty">{fetchError}</div>
      ) : (
        <>
          <p className="hint">Total applications: {data?.total ?? 0}</p>
          <ApplicationsTable items={data?.items ?? []} />
        </>
      )}
    </AppShell>
  );
}
