import { AppShell } from "../../components/app-shell";
import { getRuntimeSettings } from "../../lib/api";

export default async function SettingsPage() {
  let items: Array<{ id: string; key: string; value: unknown; description: string | null }> = [];
  let error: string | null = null;

  try {
    const response = await getRuntimeSettings();
    items = response.items;
  } catch (err) {
    error = err instanceof Error ? err.message : "Failed to fetch runtime settings";
  }

  return (
    <AppShell
      title="Runtime Settings"
      subtitle="Mutable platform configuration controlled through Management API"
    >
      {error ? (
        <div className="empty">{error}</div>
      ) : items.length === 0 ? (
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
