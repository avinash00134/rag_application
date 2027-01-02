"use client";
import { useCallback, useEffect, useState } from "react";
export type Doc = { id: string; file_name: string; file_type: string; size: number; status: string; error: string | null };
// tokens live in HttpOnly cookies; this header is what lets the server accept them
const HEADER = { "X-Requested-With": "fetch" };
export function signOut() {
  fetch("/api/v1/auth/session/logout", { method: "POST", headers: HEADER }).finally(() => { location.href = "/login"; });
}

let refreshing: Promise<boolean> | null = null; // one refresh at a time: reuse revokes all sessions
function refresh() {
  return (refreshing ??= fetch("/api/v1/auth/session/refresh", { method: "POST", headers: HEADER })
    .then(r => r.ok).finally(() => { refreshing = null; }));
}

export async function raw(path: string, init: RequestInit = {}, retry = true): Promise<Response> {
  const headers = new Headers(init.headers);
  headers.set("X-Requested-With", "fetch");
  if (typeof init.body === "string") headers.set("Content-Type", "application/json");
  const r = await fetch(`/api/v1${path}`, { ...init, headers });
  const isLogin = path === "/auth/session/login" || path === "/auth/register";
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
