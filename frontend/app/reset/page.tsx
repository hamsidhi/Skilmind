"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { post, session, type Session } from "@/lib/api";

export default function ResetPage() {
  const router = useRouter();
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (password !== confirm) return setError("The two passwords don’t match.");
    setBusy(true);
    setError("");
    try {
      const token = new URLSearchParams(window.location.search).get("token") ?? "";
      session.save(await post<Session>("/api/auth/reset", { token, password }));
      router.push("/learn");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
      setBusy(false);
    }
  }

  const field = "mt-1 w-full rounded-xl border border-line px-4 py-3 font-normal outline-none focus:border-accent";
  return (
    <form onSubmit={submit} className="card mx-auto max-w-md space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight">Choose a new password</h1>
      <label className="block text-sm font-medium">
        New password (at least 8 characters)
        <input type="password" required minLength={8} autoComplete="new-password" autoFocus className={field} value={password} onChange={(e) => setPassword(e.target.value)} />
      </label>
      <label className="block text-sm font-medium">
        Type it again
        <input type="password" required minLength={8} autoComplete="new-password" className={field} value={confirm} onChange={(e) => setConfirm(e.target.value)} />
      </label>
      {error && <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>}
      <button className="btn-primary w-full" disabled={busy}>{busy ? "Saving…" : "Save and log in"}</button>
      <p className="text-xs text-muted">For your safety, this logs you out on every other device.</p>
    </form>
  );
}
