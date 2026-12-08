"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import ProfileCard from "@/components/ProfileCard";
import { api, ApiError, getCourse, learnerId, MASTERED, patch, post, type Course, type DevLink, type Learner } from "@/lib/api";

function VerifyBanner({ learner }: { learner: Learner }) {
  const [msg, setMsg] = useState("");
  const [devLink, setDevLink] = useState<string | null>(null);
  async function resend() {
    try {
      const r = await post<DevLink>(`/api/learners/${learner.id}/resend-verification`, {});
      setDevLink(r.dev_link);
      setMsg(`We sent a new link to ${learner.email}.`);
    } catch (e) {
      setMsg(e instanceof Error ? e.message : String(e));
    }
  }
  return (
    <div role="status" className="card space-y-2 border-accent bg-accent-soft text-sm">
      <p><strong>Please confirm your email.</strong> Open the link we sent to {learner.email}. Your certificate is linked to this address, so the final exam needs it confirmed.</p>
      <div className="flex flex-wrap items-center gap-3">
        <button type="button" className="btn-ghost" onClick={resend}>Send the link again</button>
        {msg && <span className="text-muted">{msg}</span>}
        {devLink && <a className="text-accent underline" href={devLink}>Open verification link (local testing: email is not set up)</a>}
      </div>
    </div>
  );
}

export default function LearnPage() {
  const [learner, setLearner] = useState<Learner | null>(null);
  const [course, setCourse] = useState<Course | null>(null);
  const [error, setError] = useState("");
  const [missing, setMissing] = useState(false);
  const router = useRouter();

  useEffect(() => {
    (async () => {
      const id = learnerId.get();
      if (!id) return setMissing(true);
      try {
        const [l, c] = await Promise.all([api<Learner>(`/api/learners/${id}`), getCourse()]);
        setLearner(l);
        setCourse(c);
      } catch (e) {
        if (e instanceof ApiError && (e.status === 404 || e.status === 401 || e.status === 403)) { learnerId.clear(); setMissing(true); }
        else setError(e instanceof Error ? e.message : String(e));
      }
    })();
  }, []);

  if (missing) return (
    <div className="card mx-auto max-w-lg space-y-3 text-center">
      <h1 className="text-xl font-semibold">Let’s find your learning style first</h1>
      <p className="text-sm text-muted">A 5-minute check-in shapes every lesson to how you learn.</p>
      <div className="flex justify-center gap-2">
        <Link href="/onboarding" className="btn-primary">Start the check-in</Link>
        <Link href="/login" className="btn-ghost">Log in</Link>
      </div>
    </div>
  );
  if (error) return <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>;
  if (!learner || !course) return <p className="text-muted">Loading…</p>;

  const order = course.modules.flatMap((m) => m.concepts.map((c) => c.id));
  const nextIdx = learner.next_concept ? order.indexOf(learner.next_concept) : order.length;
  const done = order.filter((id) => learner.mastery[id] >= MASTERED).length;

  return (
    <div className="grid gap-8 lg:grid-cols-[1fr_320px]">
      <div className="space-y-6">
        <div>
          <p className="eyebrow">Welcome back, {learner.name}</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight">{course.title}</h1>
          <p className="mt-2 text-sm text-muted">{done} of {order.length} concepts mastered</p>
          <div className="mt-3 h-2 rounded-full bg-stone-200">
            <div className="h-2 rounded-full bg-good transition-all" style={{ width: `${(done / order.length) * 100}%` }} />
          </div>
        </div>
        {!learner.email_verified && <VerifyBanner learner={learner} />}
        {learner.certificate_id ? (
          <div className="card flex flex-wrap items-center justify-between gap-4 border-good bg-good-soft">
            <div>
              <h2 className="font-semibold text-good">You’re SkillMind certified!</h2>
              <p className="mt-1 text-sm">Share your verifiable certificate with employers.</p>
            </div>
            <Link href={`/certificate/${learner.certificate_id}`} className="btn-primary">View certificate</Link>
          </div>
        ) : learner.completed ? (
          <div className="card flex flex-wrap items-center justify-between gap-4 border-accent bg-accent-soft">
            <div>
              <h2 className="font-semibold">You’ve mastered every concept!</h2>
              <p className="mt-1 text-sm">Take the final exam to earn your certificate.</p>
            </div>
            <Link href="/exam" className="btn-primary">Take the final exam →</Link>
          </div>
        ) : (
          <Link href={`/learn/${learner.next_concept}`} className="btn-primary px-6 py-3 text-base">
            {done === 0 ? "Start your first lesson" : "Continue where you left off"} →
          </Link>
        )}
        {course.modules.map((m, mi) => (
          <section key={m.id} className="card">
            <p className="eyebrow">Module {mi + 1}</p>
            <h2 className="mt-1 text-lg font-semibold">{m.title}</h2>
            <ol className="mt-4 divide-y divide-line">
              {m.concepts.map((c) => {
                const idx = order.indexOf(c.id);
                const mastered = learner.mastery[c.id] >= MASTERED;
                const open = idx <= nextIdx;
                const pct = Math.round(learner.mastery[c.id] * 100);
                return (
                  <li key={c.id} className="flex items-center justify-between gap-3 py-3">
                    <div className="flex items-center gap-3">
                      <span aria-hidden className={`grid h-6 w-6 shrink-0 place-items-center rounded-full text-xs ${mastered ? "bg-good text-white" : open ? "border-2 border-accent" : "border border-line text-muted"}`}>
                        {mastered ? "✓" : open ? "" : "🔒"}
                      </span>
                      {open ? (
                        <Link href={`/learn/${c.id}`} className="font-medium hover:text-accent">{c.title}</Link>
                      ) : (
                        <span className="text-muted">{c.title}</span>
                      )}
                    </div>
                    <span className="text-xs text-muted">{mastered ? "Mastered" : open && pct > 0 ? `${pct}%` : open ? "Up next" : "Locked"}</span>
                  </li>
                );
              })}
            </ol>
          </section>
        ))}
      </div>
      <aside className="space-y-4 lg:sticky lg:top-6 lg:self-start">
        <ProfileCard learner={learner} />
        <div className="card space-y-4">
          <p className="eyebrow">Settings</p>
          <label className="flex items-center justify-between gap-3 text-sm">
            Teaching language
            <select className="rounded-lg border border-line bg-white px-2 py-1.5" value={learner.language}
              onChange={async (e) => setLearner(await patch<Learner>(`/api/learners/${learner.id}/settings`, { language: e.target.value }))}>
              <option value="en">English</option>
              <option value="hinglish">Hinglish</option>
            </select>
          </label>
          {learner.certificate_id && (
            <label className="flex items-start gap-3 text-sm">
              <input type="checkbox" className="mt-1" checked={learner.public_profile}
                onChange={async (e) => setLearner(await patch<Learner>(`/api/learners/${learner.id}/settings`, { public_profile: e.target.checked }))} />
              <span>Show me on the employer <Link href="/talent" className="text-accent hover:underline">talent page</Link></span>
            </label>
          )}
        </div>
        {learner.is_admin && <Link href="/admin" className="btn-ghost w-full">Pilot dashboard (admin) →</Link>}
        <button type="button" className="text-xs text-muted hover:text-ink"
          onClick={async () => { await post("/api/auth/logout", {}).catch(() => {}); learnerId.clear(); router.push("/login"); }}>
          Log out ({learner.email ?? learner.name})
        </button>
      </aside>
    </div>
  );
}
