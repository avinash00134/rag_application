"use client";
import { useState } from "react";
import { api, send } from "@/lib/api";
export default function Mfa() {
  const [secret, setSecret] = useState("");
  const [otp, setOtp] = useState("");
  const [note, setNote] = useState("");
  const run = (p: Promise<unknown>, done: string) => p.then(() => { setNote(done); setSecret(""); setOtp(""); }).catch(e => setNote(e.message));
  return (<div className="item row"><b>Two-step sign-in</b>
    <button onClick={() => api("/auth/mfa/setup", send("POST")).then(r => { setSecret(r.secret); setNote("Add this key to your authenticator app, then enter its code."); }).catch(e => setNote(e.message))}>Set up</button>
    {secret && <code className="break-all">{secret}</code>}
    <input value={otp} onChange={e => setOtp(e.target.value)} inputMode="numeric" maxLength={6} placeholder="6-digit code" />
    <button onClick={() => run(api("/auth/mfa/enable", send("POST", { otp })), "Two-step sign-in is on")}>Turn on</button>
    <button className="quiet" onClick={() => run(api("/auth/mfa/disable", send("POST", { otp })), "Two-step sign-in is off")}>Turn off</button>
    <p role="status">{note}</p></div>);
}
