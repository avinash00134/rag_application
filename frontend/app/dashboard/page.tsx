"use client";
import Link from "next/link";
import { Doc, useData } from "@/lib/api";
export default function Dashboard() {
  const stats = useData<{ chunks: number; tokens: number; vectors: number }>("/documents/stats");
  const docs = useData<Doc[]>("/documents?limit=5", 5000);
  const cards = [["Passages", stats.data?.chunks], ["Tokens", stats.data?.tokens], ["Vectors", stats.data?.vectors]] as const;
  return (<><h1>Your library</h1>
    <p role="alert">{stats.error || docs.error}</p>
    <div className="my-4 grid gap-3 sm:grid-cols-3">{cards.map(([label, n]) =>
      <div key={label} className="card"><p className="text-4xl font-extrabold">{n?.toLocaleString() ?? "…"}</p><p>{label}</p></div>)}</div>
    <div className="row mb-5"><Link href="/documents"><button>Upload documents</button></Link><Link href="/chat"><button className="quiet">Ask a question</button></Link></div>
    {docs.data?.map(d => <Link key={d.id} href={`/documents/${d.id}`} className="item row"><span>📄 {d.file_name}</span><span className={`pill ml-auto ${d.status}`}>{d.status}</span></Link>)}
    {docs.data?.length === 0 && <p className="card">No documents yet. Upload one to start asking questions.</p>}
  </>);
}
