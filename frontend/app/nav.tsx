"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { api, signOut } from "@/lib/api";
const pages = [["dashboard", "🏠"], ["documents", "📄"], ["chat", "💬"], ["settings", "⚙️"]];
export default function Nav() {
  const path = usePathname();
  if (path === "/login") return null;
  return (<nav className="row sticky top-0 z-10 px-4 py-3" style={{ background: "var(--card)", borderBottom: "1px solid var(--line)" }}>
    {pages.map(([p, icon]) => { const on = path.startsWith(`/${p}`); return (
      <Link key={p} href={`/${p}`} aria-current={on ? "page" : undefined} className="rounded-full px-4 py-1.5 font-semibold capitalize"
        style={on ? { background: "var(--mark)", color: "#171b3d" } : undefined}><span aria-hidden>{icon}</span> {p}</Link>); })}
    <button className="quiet ml-auto" onClick={async () => { await api("/auth/logout", { method: "POST" }).catch(() => {}); signOut(); }}>Sign out</button>
  </nav>);
}
