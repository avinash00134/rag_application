"use client";
import { use, useState } from "react";
import { api, Doc, send, useData } from "@/lib/api";
const strategies = ["recursive", "character", "token", "semantic", "markdown", "structure", "parent_child", "table"];
export default function Detail({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const doc = useData<Doc>(`/documents/${id}`, 3000);
  const text = useData<{ segments: { page: number | null; text: string }[] }>(`/documents/${id}/extracted-text`);
  const [o, setO] = useState({ strategy: "recursive", size: 1000, overlap: 150 });
  const [chunks, setChunks] = useState<{ tokens: number; text: string }[]>([]);
  const [note, setNote] = useState("");
  const run = (p: Promise<any>) => p.then(r => { setChunks(r.chunks ?? []); setNote(r.total ? `${r.total} chunks` : r.status); }).catch(e => setNote(e.message));
  return (<><h1>{doc.data?.file_name ?? "Document"}</h1>
    <p>Status: {doc.data?.status} {doc.data?.error}</p>
    <div className="row my-3">
      <select value={o.strategy} onChange={e => setO({ ...o, strategy: e.target.value })}>{strategies.map(s => <option key={s}>{s}</option>)}</select>
      {(["size", "overlap"] as const).map(k => <label key={k}>{k} <input type="number" className="w-24" value={o[k]} onChange={e => setO({ ...o, [k]: +e.target.value })} /></label>)}
      <button onClick={() => run(api(`/documents/${id}/chunks/preview`, send("POST", o)))}>Preview chunks</button>
      <button onClick={() => run(api(`/documents/${id}/index`, send("POST", o)))}>Index with these settings</button>
      <span>{note}</span>
    </div>
    {chunks.map((c, i) => <pre key={i} className="item whitespace-pre-wrap">{c.text}{"\n"}({c.tokens} tokens)</pre>)}
    <h1 className="mt-6">Extracted text</h1>
    {text.data?.segments.map((s, i) => <div key={i} className="item whitespace-pre-wrap">{s.page && <span className="mark">page {s.page}</span>} {s.text}</div>)}
  </>);
}
