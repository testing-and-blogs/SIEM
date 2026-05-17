import { AppShell } from "../components/app-shell";

const cards = [
  {
    title: "Sprint 5 Started",
    body: "Management UI shell, navigation, and API-backed pages are now in place."
  },
  {
    title: "Auth Integration Pending",
    body: "Next step is wiring OIDC login with Keycloak and route protection."
  },
  {
    title: "API Contract Ready",
    body: "Applications, runtime settings, and audit events are consumable from the UI."
  }
];

export default function HomePage() {
  return (
    <AppShell
      title="Management Portal"
      subtitle="Operational cockpit for applications, access, and audit visibility"
    >
      <section className="grid">
        {cards.map((card) => (
          <article key={card.title} className="card">
            <h2>{card.title}</h2>
            <p>{card.body}</p>
          </article>
        ))}
      </section>
    </AppShell>
  );
}
