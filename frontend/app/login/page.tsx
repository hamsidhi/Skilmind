"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { post, session, type DevLink, type Session } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "forgot">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [sent, setSent] = useState<DevLink | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (mode === "forgot") {
        setSent(await post<DevLink>("/api/auth/forgot", { email }));
        setBusy(false);
        return;
      }
      session.save(await post<Session>("/api/auth/login", { email, password }));
      router.push("/learn");
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
      setBusy(false);
    }
  }

  const field = "mt-1 w-full rounded-xl border border-line px-4 py-3 font-normal outline-none focus:border-accent";
  return (
    <form onSubmit={submit} className="card mx-auto max-w-md space-y-4">
      <h1 className="text-2xl font-semibold tracking-tight">{mode === "login" ? "Welcome back" : "Reset your password"}</h1>
      <label className="block text-sm font-medium">
        Email
        <input type="email" required autoComplete="email" autoFocus className={field} value={email} onChange={(e) => setEmail(e.target.value)} />
      </label>
      {mode === "login" && (
        <label className="block text-sm font-medium">
          Password
          <input type="password" required autoComplete="current-password" className={field} value={password} onChange={(e) => setPassword(e.target.value)} />
        </label>
      )}
      {error && <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>}
      {sent ? (
        <div role="status" className="space-y-2 rounded-xl bg-good-soft px-4 py-3 text-sm">
          <p>If an account exists for {email}, we’ve emailed a reset link. It works for 1 hour.</p>
          {sent.dev_link && <a className="text-accent underline" href={sent.dev_link}>Open reset link (local testing: email is not set up)</a>}
        </div>
      ) : (
        <button className="btn-primary w-full" disabled={busy}>
          {mode === "login" ? (busy ? "Logging in…" : "Log in") : busy ? "Sending…" : "Email me a reset link"}
        </button>
      )}
      <div className="flex flex-wrap justify-between gap-2 text-sm text-muted">
        <button type="button" className="text-accent hover:underline"
          onClick={() => { setMode(mode === "login" ? "forgot" : "login"); setError(""); setSent(null); }}>
          {mode === "login" ? "Forgot password?" : "← Back to log in"}
        </button>
        <span>New here? <Link href="/onboarding" className="text-accent hover:underline">Find your learning style</Link></span>
      </div>
    </form>
  );
}
