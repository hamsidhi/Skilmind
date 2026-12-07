"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api, type TalentEntry } from "@/lib/api";

export default function TalentPage() {
  const [list, setList] = useState<TalentEntry[] | null>(null);
  const [q, setQ] = useState("");
  const [error, setError] = useState("");

  useEffect(() => {
    api<TalentEntry[]>("/api/talent").then(setList).catch((e) => setError(e.message));
  }, []);

  const shown = (list ?? []).filter((t) => (t.name + " " + t.learning_style).toLowerCase().includes(q.toLowerCase()));

  return (
    <div className="space-y-6">
      <div>
        <p className="eyebrow">For employers</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">Verified Python talent</h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-muted">
          Every person here passed the same server-graded exam and a viva. Each certificate is cryptographically signed. Open one to verify it.
          Learners appear only if they choose to.
        </p>
      </div>
      <input aria-label="Search by name or learning style" placeholder="Search by name or learning style…" value={q} onChange={(e) => setQ(e.target.value)}
        className="w-full max-w-md rounded-xl border border-line bg-white px-4 py-2.5 outline-none focus:border-accent" />
      {error && <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>}
      {!list ? <p className="text-muted">Loading…</p> : shown.length === 0 ? (
        <p className="card text-sm text-muted">No certified learners listed yet.</p>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {shown.map((t) => (
            <Link key={t.certificate_id} href={`/certificate/${t.certificate_id}`} className="card block transition hover:border-accent">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="font-semibold">{t.name}</h2>
                  <p className="text-xs text-muted">{t.learning_style} · certified {t.issued}</p>
                </div>
                <span className="rounded-full bg-good-soft px-2.5 py-1 text-xs font-medium text-good">✓ Verified</span>
              </div>
              <div className="mt-4 space-y-1.5">
                {t.skills.map((s) => (
                  <div key={s.module} className="flex items-center gap-2 text-xs">
                    <span className="w-36 shrink-0 truncate text-muted">{s.module}</span>
                    <div className="h-1 flex-1 rounded-full bg-stone-200"><div className="h-1 rounded-full bg-good" style={{ width: `${s.masteryPercent}%` }} /></div>
                  </div>
                ))}
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
