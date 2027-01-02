"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { api, signOut } from "@/lib/api";
const pages = [["dashboard", "🏠"], ["documents", "📄"], ["chat", "💬"], ["settings", "⚙️"]];
export default function Nav() {
  const path = usePathname();
  if (path === "/login") return null;
  return (<aside className="side" aria-label="Main">
    <div className="brand">✨ <span className="gradient">DocMind AI</span></div>
    {pages.map(([p, icon]) => <Link key={p} href={`/${p}`} aria-current={path.startsWith(`/${p}`) ? "page" : undefined}><span aria-hidden>{icon}</span>{p}</Link>)}
    <button className="quiet ml-auto md:ml-0" onClick={async () => { await api("/auth/logout", { method: "POST" }).catch(() => {}); signOut(); }}>Sign out</button>
  </aside>);
}
