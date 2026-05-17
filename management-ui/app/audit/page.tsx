import { AppShell } from "../../components/app-shell";
import { AuditEvent, getAuditEvents } from "../../lib/api";

function AuditTable({ items }: { items: AuditEvent[] }) {
  if (items.length === 0) {
    return <div className="empty">No audit events available.</div>;
  }

  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>When (UTC)</th>
            <th>Actor</th>
            <th>Action</th>
            <th>Resource</th>
          </tr>
        </thead>
        <tbody>
          {items.map((event) => (
            <tr key={event.id}>
              <td>{event.created_at}</td>
              <td>{event.actor}</td>
              <td>{event.action}</td>
              <td>
                {event.resource_type}
                {event.resource_id ? ` (${event.resource_id})` : ""}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default async function AuditPage() {
  let data: { total: number; items: AuditEvent[] } | null = null;
  let error: string | null = null;

  try {
    data = await getAuditEvents();
  } catch (err) {
    error = err instanceof Error ? err.message : "Failed to fetch audit events";
  }

  return (
    <AppShell
      title="Audit Events"
      subtitle="Administrative activity timeline from the control plane"
    >
      {error ? (
        <div className="empty">{error}</div>
      ) : (
        <>
          <p className="hint">Total events: {data?.total ?? 0}</p>
          <AuditTable items={data?.items ?? []} />
        </>
      )}
    </AppShell>
  );
}
