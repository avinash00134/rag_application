"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { api, signOut } from "@/lib/api";
export default function Nav() {
  if (usePathname() === "/login") return null;
  return (<nav className="row border-b p-3" style={{ borderColor: "var(--line)" }}>
    {["dashboard", "documents", "chat", "settings"].map(p => <Link key={p} href={`/${p}`} className="capitalize mr-3">{p}</Link>)}
    <button className="quiet ml-auto" onClick={async () => { await api("/auth/logout", { method: "POST" }).catch(() => {}); signOut(); }}>Sign out</button>
  </nav>);
}
