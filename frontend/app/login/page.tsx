"use client";
import { useEffect, useState } from "react";
import { api, send } from "@/lib/api";
type Mode = "login" | "register" | "forgot" | "reset";
const labels = { login: "Sign in", register: "Create account", forgot: "Send reset link", reset: "Set new password" };
const demo = [
  ["What is the notice period?", "Either party may end the agreement with 60 days’ written notice."],
  ["When is rent due?", "Rent is payable on the 5th day of every month."],
  ["What does the warranty cover?", "Parts and labour are covered for 18 months from delivery."],
];
export default function Login() {
  const [mode, setMode] = useState<Mode>("login");
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [show, setShow] = useState(false);
  const [sso, setSso] = useState(false);
  const [pick, setPick] = useState(0);
  useEffect(() => { fetch("/api/v1/auth/sso/enabled").then(r => r.json()).then(d => setSso(!!d.enabled)).catch(() => {}); }, []);
  const go = (m: Mode) => { setMode(m); setNote(""); };
  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault(); setNote(""); setBusy(true);
    const f = Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>;
    try {
      if (mode === "forgot") {
        const r = await api("/auth/forgot-password", send("POST", f));
        setMode("reset"); setNote(r.reset_token ? `Development token: ${r.reset_token}` : r.message);
      } else if (mode === "reset") {
        await api("/auth/reset-password", send("POST", f)); setMode("login"); setNote("Password changed. Sign in.");
      } else {
        if (mode === "register") await api("/auth/register", send("POST", f));
        await api("/auth/session/login", send("POST", { email: f.email, password: f.password, otp: f.otp || null }));
        location.href = "/dashboard";
        return;
      }
    } catch (err) { setNote((err as Error).message); }
    setBusy(false);
  }
  const password = (name: string, label: string) => <div className="relative">
    <input name={name} type={show ? "text" : "password"} minLength={mode === "login" ? undefined : 10} placeholder={label} aria-label={label} required className="w-full !pr-16" />
    <button type="button" className="quiet absolute right-1 top-1/2 -translate-y-1/2" onClick={() => setShow(!show)}>{show ? "Hide" : "Show"}</button>
  </div>;
  return (<div className="grid min-h-[85vh] items-center gap-10 md:grid-cols-2">
    <section>
      <h1 className="!text-5xl">Ask your files. <span className="gradient">See where the answer came from.</span></h1>
      <p className="mb-4 text-lg">Pick a question to see how answers are found.</p>
      <div className="row mb-3">{demo.map(([q], i) => <button key={q} type="button" className="chip" aria-pressed={i === pick} onClick={() => setPick(i)}>{q}</button>)}</div>
      <div className="card text-lg leading-relaxed"><span key={pick} className="hl">{demo[pick][1]}</span></div>
    </section>
    <form key={mode} onSubmit={submit} className="card rise flex flex-col gap-3 !p-7">
      {mode === "login" || mode === "register"
        ? <div className="tabs">{(["login", "register"] as const).map(m => <button type="button" key={m} aria-pressed={m === mode} onClick={() => go(m)}>{labels[m]}</button>)}</div>
        : <h2 className="text-xl font-bold">{labels[mode]}</h2>}
      {mode === "register" && <input name="full_name" placeholder="Full name" aria-label="Full name" required />}
      {mode !== "reset" && <input name="email" type="email" placeholder="Email" aria-label="Email" required />}
      {mode === "login" && password("password", "Password")}
      {mode === "register" && password("password", "Password (10+ characters)")}
      {mode === "login" && <input name="otp" inputMode="numeric" maxLength={6} placeholder="Authenticator code (only if turned on)" aria-label="Authenticator code" />}
      {mode === "reset" && <><input name="token" placeholder="Reset token" aria-label="Reset token" required />{password("new_password", "New password")}</>}
      <button disabled={busy}>{busy ? "Please wait…" : labels[mode]}</button>
      <p role="status" className="break-all">{note}</p>
      {mode === "login" && sso && <a className="chip text-center" href="/api/v1/auth/sso/login">Sign in with your company account</a>}
      {mode === "login" && <button type="button" className="quiet" onClick={() => go("forgot")}>Forgot password?</button>}
      {(mode === "forgot" || mode === "reset") && <button type="button" className="quiet" onClick={() => go("login")}>Back to sign in</button>}
    </form>
  </div>);
}
