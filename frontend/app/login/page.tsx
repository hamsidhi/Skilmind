"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { post, session, type Session } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      session.save(await post<Session>("/api/auth/login", { email, password }));
      router.push("/learn");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="card mx-auto max-w-md space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight">Welcome back</h1>
      <label className="block text-sm font-medium">
        Email
        <input type="email" required autoComplete="email" autoFocus className="mt-1 w-full rounded-xl border border-line px-4 py-3 font-normal outline-none focus:border-accent"
          value={email} onChange={(e) => setEmail(e.target.value)} />
      </label>
      <label className="block text-sm font-medium">
        Password
        <input type="password" required autoComplete="current-password" className="mt-1 w-full rounded-xl border border-line px-4 py-3 font-normal outline-none focus:border-accent"
          value={password} onChange={(e) => setPassword(e.target.value)} />
      </label>
      {error && <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>}
      <button className="btn-primary w-full" disabled={busy}>{busy ? "Logging in…" : "Log in"}</button>
      <p className="text-sm text-muted">New here? <Link href="/onboarding" className="text-accent hover:underline">Find your learning style</Link></p>
    </form>
  );
}
