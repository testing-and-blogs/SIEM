import { AppShell } from "../components/app-shell";
import { getApplications, getAuditEvents, getRuntimeSettings } from "../lib/api";

export default async function HomePage() {
  const [applications, auditEvents, runtimeSettings] = await Promise.all([
    getApplications(),
    getAuditEvents(),
    getRuntimeSettings()
  ]);

  const cards = [
    {
      title: "Applications",
      value: applications.total.toString(),
      body: "Registered applications under centralized monitoring."
    },
    {
      title: "Runtime Settings",
      value: runtimeSettings.items.length.toString(),
      body: "Tunable platform settings currently defined."
    },
    {
      title: "Recent Audit Events",
      value: auditEvents.total.toString(),
      body: "Administrative actions tracked for governance and traceability."
    }
  ];

  return (
    <AppShell
      title="Management Portal"
      subtitle="Operational cockpit for applications, access, and audit visibility"
    >
      <section className="grid">
        {cards.map((card) => (
          <article key={card.title} className="card">
            <h2>{card.title}</h2>
            <p className="stat">{card.value}</p>
            <p>{card.body}</p>
          </article>
        ))}
      </section>
    </AppShell>
  );
}
