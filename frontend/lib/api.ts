"use client";
import { useCallback, useEffect, useState } from "react";
export type Doc = { id: string; file_name: string; file_type: string; size: number; status: string; error: string | null };
export const tokens = {
  get: (k: "access_token" | "refresh_token") => sessionStorage.getItem(k),
  set: (t: any) => { sessionStorage.setItem("access_token", t.access_token); sessionStorage.setItem("refresh_token", t.refresh_token); },
};
export function signOut() { sessionStorage.clear(); location.href = "/login"; }

let refreshing: Promise<boolean> | null = null; // one refresh at a time: reuse revokes all sessions
function refresh() {
  return (refreshing ??= fetch("/api/v1/auth/refresh", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refresh_token: tokens.get("refresh_token") }) })
    .then(async r => { if (r.ok) tokens.set(await r.json()); return r.ok; })
    .finally(() => { refreshing = null; }));
}

export async function raw(path: string, init: RequestInit = {}, retry = true): Promise<Response> {
  const headers = new Headers(init.headers);
  const t = tokens.get("access_token");
  if (t) headers.set("Authorization", `Bearer ${t}`);
  if (typeof init.body === "string") headers.set("Content-Type", "application/json");
  const r = await fetch(`/api/v1${path}`, { ...init, headers });
  const isLogin = path === "/auth/login" || path === "/auth/register";
  if (r.status === 401 && retry && !isLogin) {
    if (await refresh()) return raw(path, init, false);
    signOut();
  }
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(e.error || e.detail?.[0]?.msg || `Request failed (${r.status})`);
  }
  return r;
}
export async function api<T = any>(path: string, init?: RequestInit): Promise<T> {
  const r = await raw(path, init);
  return (r.status === 204 ? null : await r.json()) as T;
}
export const send = (method: string, body?: unknown): RequestInit => ({ method, body: body ? JSON.stringify(body) : undefined });

export function useData<T>(path: string | null, poll = 0) {
  const [data, setData] = useState<T>();
  const [error, setError] = useState("");
  const load = useCallback(() => {
    if (path) api<T>(path).then(d => { setData(d); setError(""); }).catch(e => setError(e.message));
  }, [path]);
  useEffect(() => { load(); if (poll) { const i = setInterval(load, poll); return () => clearInterval(i); } }, [load, poll]);
  return { data, error, load };
}
