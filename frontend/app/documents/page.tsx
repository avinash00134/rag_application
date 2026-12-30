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
    <input type="file" multiple onChange={e => e.target.files && add(e.target.files)} aria-label="Upload documents" />
    {Object.entries(log).map(([n, s]) => <p key={n}>{n}: {s}</p>)}
    <p role="alert">{error}</p>
    {data?.map(d => <div key={d.id} className="item row">
      <Link href={`/documents/${d.id}`} className="underline">{d.file_name}</Link>
      <span>{d.status}{d.error && `: ${d.error}`}</span>
      <span className="ml-auto">
        <button className="quiet" onClick={() => { const n = prompt("New name", d.file_name); if (n) act(api(`/documents/${d.id}`, send("PATCH", { file_name: n }))); }}>Rename</button>
        <button className="quiet" onClick={() => act(api(`/documents/${d.id}/reprocess`, send("POST")))}>Reprocess</button>
        <button className="quiet" onClick={() => confirm(`Delete ${d.file_name}?`) && act(api(`/documents/${d.id}`, send("DELETE")))}>Delete</button>
      </span></div>)}
    <div className="row mt-3"><button disabled={!page} onClick={() => setPage(page - 1)}>Previous</button>
      <button disabled={(data?.length ?? 0) < 20} onClick={() => setPage(page + 1)}>Next</button></div>
  </>);
}
