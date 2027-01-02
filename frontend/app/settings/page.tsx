"use client";
import { useState } from "react";
import Mfa from "./mfa";
import { api, send, signOut, useData } from "@/lib/api";
export default function Settings() {
  const me = useData<{ email: string; full_name: string; role: string }>("/auth/me");
  const [note, setNote] = useState("");
  const submit = (path: string, method: string, after: () => void) => (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (method === "DELETE" && !confirm("Delete your account and all data?")) return;
    api(path, send(method, Object.fromEntries(new FormData(e.currentTarget)))).then(after).catch(x => setNote(x.message));
  };
  return (<><h1>Profile and settings</h1><p>{me.data?.email} ({me.data?.role})</p><p role="status">{note}</p>
    <Mfa />
    <form className="row item" onSubmit={submit("/auth/me", "PATCH", () => setNote("Name saved"))}>
      <input name="full_name" key={me.data?.full_name} defaultValue={me.data?.full_name} required /><button>Save name</button></form>
    <form className="row item" onSubmit={submit("/auth/change-password", "POST", signOut)}>
      <input name="current_password" type="password" placeholder="Current password" required />
      <input name="new_password" type="password" minLength={10} placeholder="New password" required /><button>Change password</button></form>
    <form className="row item" onSubmit={submit("/auth/me", "DELETE", signOut)}>
      <input name="password" type="password" placeholder="Password" required /><button>Delete account</button></form>
  </>);
}
