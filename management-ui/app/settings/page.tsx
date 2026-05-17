import { patchRuntimeSettingsAction } from "../actions/management";
import { AppShell } from "../../components/app-shell";
import { getRuntimeSettings } from "../../lib/api";

type SettingsPageProps = {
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

export default async function SettingsPage({ searchParams }: SettingsPageProps) {
  const message = decode(searchParams?.message);
  const actionError = decode(searchParams?.error);
  const response = await getRuntimeSettings();
  const items = response.items;

  return (
    <AppShell
      title="Runtime Settings"
      subtitle="Mutable platform configuration controlled through Management API"
    >
      <section className="card">
        <h2>Update or add setting</h2>
        <form action={patchRuntimeSettingsAction} className="form-grid">
          <label>
            Key
            <input name="key" required placeholder="loki_retention" />
          </label>
          <label>
            Value (JSON or plain text)
            <input name="value" required placeholder="30d or {&quot;days&quot;:30}" />
          </label>
          <label className="full">
            Description
            <input name="description" placeholder="Retention period for Loki logs" />
          </label>
          <button type="submit">Apply</button>
        </form>
      </section>

      {message ? <div className="banner ok">{message}</div> : null}
      {actionError ? <div className="banner err">{actionError}</div> : null}

      {items.length === 0 ? (
        <div className="empty">No runtime settings configured yet.</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Key</th>
                <th>Value</th>
                <th>Description</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td>{item.key}</td>
                  <td>{JSON.stringify(item.value)}</td>
                  <td>{item.description ?? "-"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </AppShell>
  );
}
