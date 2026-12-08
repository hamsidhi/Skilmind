"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { api, type AdminOverview } from "@/lib/api";

const MOTIVATION: Record<string, string> = {
  placement: "Placement", career_switch: "Career switch", upskill: "Upskill", freelance: "Freelance", credibility: "Credibility", curiosity: "Curiosity",
};

function Stat({ label, value }: { label: string; value: number | string }) {
  return (
    <div className="card">
      <p className="text-xs text-muted">{label}</p>
      <p className="mt-1 text-2xl font-semibold">{value}</p>
    </div>
  );
}

export default function AdminPage() {
  const [data, setData] = useState<AdminOverview | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    api<AdminOverview>("/api/admin/overview").then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return (
    <div className="mx-auto max-w-lg space-y-3">
      <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>
      <Link href="/login" className="btn-ghost">Log in with an admin account</Link>
    </div>
  );
  if (!data) return <p className="text-muted">Loading…</p>;
  const t = data.totals;
  const pct = (a: number, b: number) => (b ? `${Math.round((100 * a) / b)}%` : "–");
  // The lessons that most need attention: many failures, re-explains or thumbs-down per learner who reached them.
  const trouble = [...data.concepts]
    .map((c) => ({ ...c, score: c.reached ? (c.exercise_fails + c.quiz_wrong + 2 * c.explain_differently + 3 * c.not_helpful) / c.reached : 0 }))
    .filter((c) => c.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, 5);

  return (
    <div className="space-y-8">
      <div>
        <p className="eyebrow">Admin</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">Pilot dashboard</h1>
        <p className="mt-2 text-sm text-muted">Who joined, how far they got, where they get stuck, and which learning styles do best.</p>
      </div>

      <section className="grid gap-3 sm:grid-cols-3 lg:grid-cols-6">
        <Stat label="Learners" value={t.learners} />
        <Stat label="Email confirmed" value={`${t.verified} (${pct(t.verified, t.learners)})`} />
        <Stat label="Finished course" value={`${t.finished_course} (${pct(t.finished_course, t.learners)})`} />
        <Stat label="Exam attempts" value={t.exam_attempts} />
        <Stat label="Certified" value={`${t.certified} (${pct(t.certified, t.learners)})`} />
        <Stat label="Feedback notes" value={t.feedback} />
      </section>

      <section className="grid gap-6 lg:grid-cols-2">
        <div className="card">
          <h2 className="font-semibold">Learning styles</h2>
          <p className="mt-1 text-xs text-muted">Does each style get through the course? Compare average concepts mastered and certification rate.</p>
          <table className="mt-4 w-full text-sm">
            <thead><tr className="text-left text-xs text-muted"><th className="py-1">Style</th><th>Learners</th><th>Avg mastered</th><th>Certified</th></tr></thead>
            <tbody>
              {data.personas.map((p) => (
                <tr key={p.persona} className="border-t border-line"><td className="py-2">{p.persona}</td><td>{p.learners}</td><td>{p.avg_mastered} / {data.concepts.length}</td><td>{pct(p.certified, p.learners)}</td></tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="card">
          <h2 className="font-semibold">Lessons that need attention</h2>
          <p className="mt-1 text-xs text-muted">Most failed tries, re-explains and thumbs-down per learner.</p>
          {trouble.length === 0 ? <p className="mt-4 text-sm text-muted">Nothing stands out yet.</p> : (
            <ol className="mt-4 space-y-2 text-sm">
              {trouble.map((c) => (
                <li key={c.id} className="flex justify-between gap-3 border-t border-line pt-2">
                  <span>{c.title}</span>
                  <span className="text-xs text-muted">{c.exercise_fails} failed tries · {c.quiz_wrong} wrong answers · {c.explain_differently} re-explains · {c.not_helpful} 👎</span>
                </li>
              ))}
            </ol>
          )}
        </div>
      </section>

      <section className="card overflow-x-auto">
        <h2 className="font-semibold">Course funnel</h2>
        <p className="mt-1 text-xs text-muted">How many learners opened and mastered each concept. A sharp drop shows where people give up.</p>
        <table className="mt-4 w-full min-w-[640px] text-sm">
          <thead><tr className="text-left text-xs text-muted"><th className="py-1">Concept</th><th>Opened</th><th>Mastered</th><th>Failed tries</th><th>Wrong answers</th><th>Re-explains</th><th>👍 / 👎</th></tr></thead>
          <tbody>
            {data.concepts.map((c) => (
              <tr key={c.id} className="border-t border-line">
                <td className="py-1.5">{c.title}</td><td>{c.reached}</td><td>{c.mastered}</td><td>{c.exercise_fails}</td><td>{c.quiz_wrong}</td><td>{c.explain_differently}</td><td>{c.helpful} / {c.not_helpful}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card overflow-x-auto">
        <h2 className="font-semibold">Learners</h2>
        <table className="mt-4 w-full min-w-[760px] text-sm">
          <thead><tr className="text-left text-xs text-muted"><th className="py-1">Name</th><th>Email</th><th>Style</th><th>Goal</th><th>Progress</th><th>Exam</th><th>Last active (UTC)</th></tr></thead>
          <tbody>
            {data.learners.map((l) => (
              <tr key={l.id} className="border-t border-line">
                <td className="py-1.5">{l.name}</td>
                <td>{l.email}{!l.verified && <span className="ml-1 text-xs text-muted">(unconfirmed)</span>}</td>
                <td>{l.persona}</td>
                <td>{MOTIVATION[l.motivation] ?? l.motivation}</td>
                <td>{l.mastered} / {l.total}</td>
                <td>{l.certified ? "✓ Certified" : l.exam_attempts ? `${l.exam_attempts} tries` : "–"}</td>
                <td className="text-muted">{l.last_active}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card">
        <h2 className="font-semibold">Recent lesson feedback</h2>
        {data.feedback.length === 0 ? <p className="mt-3 text-sm text-muted">No feedback yet.</p> : (
          <ul className="mt-3 space-y-2 text-sm">
            {data.feedback.map((f, i) => (
              <li key={i} className="border-t border-line pt-2">
                <span aria-label={f.helpful ? "helpful" : "not helpful"}>{f.helpful ? "👍" : "👎"}</span> <strong>{f.concept}</strong>
                <span className="text-xs text-muted"> · {f.name} · {f.when}</span>
                {f.comment && <p className="mt-1 text-muted">“{f.comment}”</p>}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
