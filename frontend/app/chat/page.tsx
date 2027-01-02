"use client";
import { useEffect, useRef, useState } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { api, raw, send, useData } from "@/lib/api";
type Source = { ref?: string; file_name: string; page: number | null };
type Msg = { role: string; content: string; sources: Source[] };
type Conv = { id: string; title: string; domain: string };
const domains = ["general", "healthcare", "legal", "finance", "real_estate", "education", "hospitality"];
const clean = (text: string) => text.replace(/[ \t]*\[[^\[\]\n]+\.(?:pdf|docx?|txt|md|csv|json|xlsx?|pptx|html|xml|png|jpe?g|tiff)(?:,\s*page\s*(?:\d+|-))?\]/gi, "").replace(/ ?\[S\d+(?:,\s*S\d+)*\]/g, "");
// only the files and pages the answer actually cited, each listed once
function cited(m: Msg) {
  const used = new Set(m.content.match(/S\d+/g) ?? []);
  return [...new Set(m.sources.filter(s => s.ref && used.has(s.ref)).map(s => `${s.file_name}${s.page ? `, page ${s.page}` : ""}`))];
}
export default function Chat() {
  const list = useData<Conv[]>("/conversations?limit=100");
  const [conv, setConv] = useState<Conv>();
  const [threads, setThreads] = useState<string[]>([]);
  const [thread, setThread] = useState("");
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [status, setStatus] = useState("");
  const [busy, setBusy] = useState(false);
  const current = useRef("");
  const latest = useRef(0);
  const [ideas, setIdeas] = useState<string[]>([]);
  const end = useRef<HTMLDivElement>(null);
  useEffect(() => { end.current?.scrollIntoView({ block: "nearest" }); }, [messages]);
  useEffect(() => {
    current.current = thread; setMessages([]); setIdeas([]);
    if (conv && thread) api<Msg[]>(`/conversations/${conv.id}/messages?thread_id=${thread}&limit=200`)
      .then(m => current.current === thread && setMessages(m)).catch(e => setStatus(e.message));
  }, [conv?.id, thread]);
  const fail = (e: Error) => setStatus(e.message);
  async function open(c: Conv) {
    const d = await api(`/conversations/${c.id}`); setConv(c); setThreads(d.thread_ids); setThread(d.thread_ids[0]);
  }
  async function create() { const c = await api("/conversations", send("POST", {})); list.load(); await open(c); }
  async function change(body: object) {
    const c = await api<Conv>(`/conversations/${conv!.id}`, send("PATCH", body)); setConv(c); list.load();
  }
  async function ask(e: React.FormEvent) {
    e.preventDefault();
    const question = input.trim(), id = thread;
    if (!question || busy) return;
    setInput(""); setIdeas([]); setBusy(true);
    const turn = ++latest.current; setStatus("Searching your documents…");
    setMessages(m => [...m, { role: "user", content: question, sources: [] }, { role: "assistant", content: "", sources: [] }]);
    const update = (fn: (m: Msg) => Msg) => current.current === id && setMessages(all => [...all.slice(0, -1), fn(all[all.length - 1])]);
    try {
      const r = await raw("/chat/stream", send("POST", { thread_id: id, message: question, request_id: crypto.randomUUID() }));
      const reader = r.body!.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        const parts = (buffer + value).split("\n\n"); buffer = parts.pop()!;
        for (const part of parts) {
          const [head, body] = part.split("\n"), event = head.slice(7), data = JSON.parse(body.slice(6));
          if (event === "token") update(m => ({ ...m, content: m.content + data.content }));
          if (event === "citation") update(m => ({ ...m, sources: [...m.sources, data] }));
          if (event === "done") setBusy(false);
          if (event === "suggestions" && current.current === id && latest.current === turn) setIdeas(data.questions);
          if (event === "status") setStatus(data.stage === "retrieval" ? "Searching your documents…" : "Writing…");
          if (event === "error") setStatus(data.message);
          if (event === "done") setStatus(s => data.status === "failed" ? s : data.status === "cancelled" ? "Stopped" : (data.warnings ?? []).join(" "));
        }
      }
    } catch (err) { fail(err as Error); }
    if (latest.current === turn) setBusy(false);
  }
  return (<div className="grid gap-4 md:grid-cols-[14rem_1fr]">
    <aside className="card h-fit max-h-[calc(100dvh-7rem)] overflow-y-auto"><button className="w-full" onClick={() => create().catch(fail)}>New conversation</button>
      {list.data?.map(c => <button key={c.id} className={`quiet block text-left ${c.id === conv?.id ? "font-bold" : ""}`} disabled={busy} onClick={() => open(c).catch(fail)}>{c.title}</button>)}
    </aside>
    {!conv ? <div className="card py-16 text-center"><p className="text-5xl" aria-hidden>💬</p><h1>Ask your documents</h1><p>Start a new conversation or pick one from the list. {status}</p></div> : <section className="flex h-[calc(100dvh-7rem)] min-w-0 flex-col">
      <div className="row">
        <select aria-label="Domain" value={conv.domain} onChange={e => change({ domain: e.target.value }).catch(fail)}>{[...new Set([...domains, conv.domain])].map(d => <option key={d}>{d}</option>)}</select>
        <select aria-label="Thread" value={thread} disabled={busy} onChange={e => setThread(e.target.value)}>{threads.map((t, i) => <option key={t} value={t}>Thread {i + 1}</option>)}</select>
        <button className="quiet" disabled={busy} onClick={() => api(`/conversations/${conv.id}/threads`, send("POST")).then(t => { setThreads(x => [...x, t.thread_id]); setThread(t.thread_id); }).catch(fail)}>New thread</button>
        <button className="quiet" onClick={() => { const title = prompt("Title", conv.title); if (title) change({ title }).catch(fail); }}>Rename</button>
        <button className="quiet" disabled={busy} onClick={() => confirm("Clear all messages?") && api(`/conversations/${conv.id}/messages`, send("DELETE")).then(() => setMessages([])).catch(fail)}>Clear</button>
        <button className="quiet" disabled={busy} onClick={() => confirm("Delete conversation?") && api(`/conversations/${conv.id}`, send("DELETE")).then(() => { setConv(undefined); setThread(""); list.load(); }).catch(fail)}>Delete</button>
      </div>
      {messages.length === 0 && <div className="row my-6">{["Summarise my documents", "What are the key dates?", "List the main obligations"].map(q =>
        <button key={q} className="quiet card" onClick={() => setInput(q)}>{q}</button>)}</div>}
      <div className="mt-4 min-h-0 flex-1 overflow-y-auto">{messages.map((m, i) => m.role === "user" ? <div key={i} className="mine">{m.content}</div> : <div key={i} className="card">
        <div className="answer">{m.content ? <Markdown remarkPlugins={[remarkGfm]}>{clean(m.content)}</Markdown> : <span className="dots" aria-label="Writing" />}</div>
        {m.content && <button className="quiet" onClick={() => navigator.clipboard.writeText(clean(m.content)).then(() => setStatus("Answer copied"))}>Copy answer</button>}
        <div className="row">{cited(m).map(s => <span key={s} className="mark">{s}</span>)}</div>
      </div>)}<div ref={end} /></div>
      <p role="status">{status}</p>
      {!busy && <div className="row">{ideas.map(q => <button key={q} className="quiet card" onClick={() => setInput(q)}>{q}</button>)}</div>}
      <form onSubmit={ask} className="mt-2 flex shrink-0 gap-2"><input className="min-w-0 flex-1" value={input} onChange={e => setInput(e.target.value)} placeholder="Ask about your documents" />
        {busy ? <button type="button" onClick={() => api(`/chat/${thread}/cancel`, send("POST")).catch(fail)}>Stop</button> : <button>Send</button>}</form>
    </section>}
  </div>);
}
