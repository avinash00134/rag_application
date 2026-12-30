"use client";
import { useState } from "react";
import { api, send, tokens } from "@/lib/api";
export default function Login() {
  const [mode, setMode] = useState<"login" | "register" | "forgot" | "reset">("login");
  const [note, setNote] = useState("");
  async function submit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault(); setNote("");
    const f = Object.fromEntries(new FormData(e.currentTarget)) as Record<string, string>;
    try {
      if (mode === "forgot") {
        const r = await api("/auth/forgot-password", send("POST", f));
        setMode("reset"); setNote(r.reset_token ? `Development token: ${r.reset_token}` : r.message);
      } else if (mode === "reset") {
        await api("/auth/reset-password", send("POST", f)); setMode("login"); setNote("Password changed. Sign in.");
      } else {
        if (mode === "register") await api("/auth/register", send("POST", f));
        tokens.set(await api("/auth/login", send("POST", { email: f.email, password: f.password })));
        location.href = "/dashboard";
      }
    } catch (err) { setNote((err as Error).message); }
  }
  const labels = { login: "Sign in", register: "Create account", forgot: "Send reset", reset: "Set new password" };
  return (<form onSubmit={submit} className="mx-auto mt-16 flex max-w-sm flex-col gap-3">
    <h1>{labels[mode]}</h1>
    {mode === "register" && <input name="full_name" placeholder="Full name" required />}
    {mode !== "reset" && <input name="email" type="email" placeholder="Email" required />}
    {(mode === "login" || mode === "register") && <input name="password" type="password" placeholder="Password (10+ characters)" required />}
    {mode === "reset" && <><input name="token" placeholder="Reset token" required />
      <input name="new_password" type="password" minLength={10} placeholder="New password" required /></>}
    <button>{labels[mode]}</button>
    <p role="status" className="break-all">{note}</p>
    <div className="row">{(["login", "register", "forgot"] as const).filter(m => m !== mode).map(m =>
      <button type="button" key={m} className="quiet" onClick={() => setMode(m)}>{m === "forgot" ? "Forgot password" : labels[m]}</button>)}</div>
  </form>);
}
