import { AppShell } from "../../components/app-shell";
import { Application, getApplications } from "../../lib/api";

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
          </tr>
        </thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.id}>
              <td>{item.name}</td>
              <td>{item.slug}</td>
              <td>{item.owner ?? "-"}</td>
              <td>
                <span className="pill">{item.status}</span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function ApplicationsPage() {
  let data: { total: number; items: Application[] } | null = null;
  let error: string | null = null;

  try {
    data = await getApplications();
  } catch (err) {
    error = err instanceof Error ? err.message : "Failed to fetch applications";
  }

  return (
    <AppShell
      title="Applications"
      subtitle="Application catalog from Management API"
    >
      {error ? (
        <div className="empty">{error}</div>
      ) : (
        <>
          <p className="hint">Total applications: {data?.total ?? 0}</p>
          <ApplicationsTable items={data?.items ?? []} />
        </>
      )}
    </AppShell>
  );
}
