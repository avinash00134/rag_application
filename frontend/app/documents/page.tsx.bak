"use client";
import Link from "next/link";
import { useState } from "react";
import { api, Doc, send, tokens, useData } from "@/lib/api";
function upload(file: File, progress: (p: number) => void) {
  return new Promise<void>((done, fail) => {
    const x = new XMLHttpRequest(), form = new FormData();
    form.append("file", file);
    x.open("POST", "/api/v1/documents/upload");
    x.setRequestHeader("Authorization", `Bearer ${tokens.get("access_token")}`);
    x.upload.onprogress = e => progress(Math.round((100 * e.loaded) / e.total));
    x.onload = () => x.status < 300 ? done() : fail(new Error(JSON.parse(x.responseText || "{}").error || "Upload failed"));
    x.onerror = () => fail(new Error("Network error"));
    x.send(form);
  });
}
export default function Documents() {
  const [page, setPage] = useState(0);
  const { data, error, load } = useData<Doc[]>(`/documents?limit=20&offset=${page * 20}`, 3000);
  const [log, setLog] = useState<Record<string, string>>({});
  const [over, setOver] = useState(false);
  const [find, setFind] = useState("");
  async function add(files: FileList) {
    for (const f of Array.from(files)) {
      const say = (s: string) => setLog(l => ({ ...l, [f.name]: s }));
      try { await api("/auth/me"); await upload(f, p => say(`${p}%`)); say("Uploaded"); }
      catch (e) { say((e as Error).message); }
      load();
    }
  }
  const act = (p: Promise<unknown>) => p.then(load).catch(e => alert(e.message));
  return (<><h1>Documents</h1>
    <label className={`drop ${over ? "over" : ""}`} onDragOver={e => { e.preventDefault(); setOver(true); }} onDragLeave={() => setOver(false)}
      onDrop={e => { e.preventDefault(); setOver(false); add(e.dataTransfer.files); }}>
      <span className="block text-4xl" aria-hidden>📥</span><b>Drop files here</b> or click to choose
      <input type="file" multiple className="sr-only" onChange={e => e.target.files && add(e.target.files)} />
    </label>
    {Object.entries(log).map(([n, s]) => <div key={n} className="card">{n}: {s}
      {s.endsWith("%") && <div className="bar mt-2"><i style={{ width: s }} /></div>}</div>)}
    <input className="mb-3 w-full" placeholder="Filter this page by name" value={find} onChange={e => setFind(e.target.value)} />
    <p role="alert">{error}</p>
    {data?.filter(d => d.file_name.toLowerCase().includes(find.toLowerCase())).map(d => <div key={d.id} className="item row">
      <Link href={`/documents/${d.id}`} className="underline">{d.file_name}</Link>
      <span className={`pill ${d.status}`}>{d.status}</span>{d.error && <span>{d.error}</span>}
      <span className="ml-auto">
        <button className="quiet" onClick={() => { const n = prompt("New name", d.file_name); if (n) act(api(`/documents/${d.id}`, send("PATCH", { file_name: n }))); }}>Rename</button>
        <button className="quiet" onClick={() => act(api(`/documents/${d.id}/reprocess`, send("POST")))}>Reprocess</button>
        <button className="quiet" onClick={() => confirm(`Delete ${d.file_name}?`) && act(api(`/documents/${d.id}`, send("DELETE")))}>Delete</button>
      </span></div>)}
    <div className="row mt-3"><button disabled={!page} onClick={() => setPage(page - 1)}>Previous</button>
      <button disabled={(data?.length ?? 0) < 20} onClick={() => setPage(page + 1)}>Next</button></div>
  </>);
}
