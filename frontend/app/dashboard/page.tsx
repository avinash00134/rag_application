"use client";
import Link from "next/link";
import { Doc, useData } from "@/lib/api";
export default function Dashboard() {
  const stats = useData<{ chunks: number; tokens: number; vectors: number }>("/documents/stats");
  const docs = useData<Doc[]>("/documents?limit=5");
  return (<><h1>Your library</h1>
    <p>{stats.error || (stats.data ? `${stats.data.chunks} passages indexed, ${stats.data.tokens} tokens, ${stats.data.vectors} vectors.` : "Loading…")}</p>
    {docs.data?.map(d => <div key={d.id} className="item row"><Link href={`/documents/${d.id}`}>{d.file_name}</Link><span className="ml-auto">{d.status}</span></div>)}
    {docs.data?.length === 0 && <p><Link href="/documents" className="underline">Upload your first document</Link></p>}
  </>);
}
