"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { post } from "@/lib/api";

export default function VerifyPage() {
  const [state, setState] = useState<"checking" | "ok" | "bad">("checking");
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      const token = new URLSearchParams(window.location.search).get("token") ?? "";
      try {
        await post("/api/auth/verify", { token });
        setState("ok");
      } catch (e) {
        setError(e instanceof Error ? e.message : String(e));
        setState("bad");
      }
    })();
  }, []);

  return (
    <div className="card mx-auto max-w-md space-y-4 text-center" aria-live="polite">
      {state === "checking" && <p className="text-muted">Confirming your email…</p>}
      {state === "ok" && <>
        <h1 className="text-2xl font-semibold tracking-tight text-good">Email confirmed ✓</h1>
        <p className="text-sm text-muted">Thanks! Your certificate will be linked to this address.</p>
        <Link href="/learn" className="btn-primary">Go to my course</Link>
      </>}
      {state === "bad" && <>
        <h1 className="text-xl font-semibold">We couldn’t confirm your email</h1>
        <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>
        <Link href="/learn" className="btn-ghost">Go to my course</Link>
      </>}
    </div>
  );
}
