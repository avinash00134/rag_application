"use client";
import Link from "next/link";
import { Doc, useData } from "@/lib/api";
export default function Dashboard() {
  const me = useData<{ full_name: string }>("/auth/me");
  const stats = useData<{ chunks: number; tokens: number; vectors: number }>("/documents/stats");
  const docs = useData<Doc[]>("/documents?limit=100", 5000);
  const ready = docs.data?.filter(d => d.status === "indexed").length;
  const total = docs.data?.length ?? 0;
  const cards = [["📄", "Documents", total], ["✅", "Ready to ask", ready], ["🧩", "Passages", stats.data?.chunks], ["🔤", "Tokens", stats.data?.tokens]] as const;
  return (<>
    <section className="banner"><h1>Hello{me.data ? `, ${me.data.full_name.split(" ")[0]}` : ""}. What would you like to know?</h1>
      <div className="row"><Link className="chip" href="/chat">💬 Ask your documents</Link><Link className="chip" href="/documents">📥 Upload files</Link></div></section>
    <p role="alert">{stats.error || docs.error}</p>
    <div className="mb-5 grid grid-cols-2 gap-3 lg:grid-cols-4">{cards.map(([icon, label, n]) =>
      <div key={label} className="card"><p aria-hidden className="text-2xl">{icon}</p><p className="text-3xl font-extrabold">{n?.toLocaleString() ?? "…"}</p><p>{label}</p></div>)}</div>
    {total > 0 && <div className="card"><p className="mb-2">{ready} of {total} documents ready</p><div className="bar"><i style={{ width: `${(100 * (ready ?? 0)) / total}%` }} /></div></div>}
    <h2 className="my-3 text-xl font-bold">Recent documents</h2>
    {docs.data?.slice(0, 5).map(d => <Link key={d.id} href={`/documents/${d.id}`} className="item row"><span>📄 {d.file_name}</span><span className={`pill ml-auto ${d.status}`}>{d.status}</span></Link>)}
    {docs.data?.length === 0 && <p className="card">No documents yet. Upload one to start asking questions.</p>}
  </>);
}
