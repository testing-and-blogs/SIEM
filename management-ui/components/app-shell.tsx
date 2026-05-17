import Link from "next/link";
import { ReactNode } from "react";

const links = [
  { href: "/", label: "Overview" },
  { href: "/applications", label: "Applications" },
  { href: "/settings", label: "Runtime Settings" },
  { href: "/audit", label: "Audit Events" }
];

export function AppShell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  return (
    <div className="page">
      <header className="topbar">
        <div className="brand">
          <p className="kicker">SIEM Control Plane</p>
          <h1>{title}</h1>
          <p className="subtitle">{subtitle}</p>
        </div>
        <nav className="nav">
          {links.map((link) => (
            <Link key={link.href} href={link.href}>
              {link.label}
            </Link>
          ))}
        </nav>
      </header>
      <main className="content">{children}</main>
    </div>
  );
}
