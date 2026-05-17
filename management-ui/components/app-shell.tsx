import Link from "next/link";
import { ReactNode } from "react";

import { logoutAction } from "../app/actions/auth";
import { getSessionDisplayUser } from "../lib/session";

const links = [
  { href: "/", label: "Overview" },
  { href: "/applications", label: "Applications" },
  { href: "/settings", label: "Runtime Settings" },
  { href: "/audit", label: "Audit Events" }
];

export function AppShell({ title, subtitle, children }: { title: string; subtitle: string; children: ReactNode }) {
  const user = getSessionDisplayUser();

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
          <span className="user-pill">{user}</span>
          <form action={logoutAction}>
            <button type="submit" className="ghost-btn">
              Sign out
            </button>
          </form>
        </nav>
      </header>
      <main className="content">{children}</main>
    </div>
  );
}
