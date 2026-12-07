"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import CodeRunner from "@/components/CodeRunner";
import ProfileCard from "@/components/ProfileCard";
import { api, getCourse, learnerId, post, type Learner, type Onboarding, type Question } from "@/lib/api";
import { loadPython } from "@/lib/python";

type Step = { kind: "name" } | { kind: "question"; q: Question } | { kind: "code" } | { kind: "done" };

export default function OnboardingPage() {
  const router = useRouter();
  const [data, setData] = useState<Onboarding | null>(null);
  const [harness, setHarness] = useState("");
  const [error, setError] = useState("");
  const [i, setI] = useState(0);
  const [name, setName] = useState("");
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [coding, setCoding] = useState<{ seconds: number; attempts: number } | null>(null);
  const [learner, setLearner] = useState<Learner | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    Promise.all([api<Onboarding>("/api/onboarding"), getCourse()])
      .then(([o, c]) => { setData(o); setHarness(c.harness); })
      .catch((e) => setError(e.message));
    loadPython().catch(() => {}); // warm up the Python runtime for the coding task
  }, []);

  if (error) return <ErrorBox message={error} />;
  if (!data) return <p className="text-muted">Loading…</p>;

  const steps: Step[] = [
    { kind: "name" },
    ...data.questions.map((q) => ({ kind: "question" as const, q })),
    { kind: "question", q: data.explanation_pick },
    { kind: "question", q: data.order_pick },
    { kind: "code" },
    { kind: "done" },
  ];
  const step = steps[i];
  const next = () => setI((n) => Math.min(n + 1, steps.length - 1));

  async function submit(c: { seconds: number; attempts: number } | null) {
    setSubmitting(true);
    setError("");
    try {
      const l = await post<Learner>("/api/learners", {
        name: name.trim(), answers,
        coding_seconds: c?.seconds ?? null, coding_attempts: c?.attempts ?? null,
      });
      learnerId.set(l.id);
      setLearner(l);
      next();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="mx-auto max-w-2xl">
      {step.kind !== "done" && (
        <div className="mb-8">
          <div className="flex justify-between text-xs text-muted">
            <span>Getting to know you</span>
            <span>{i + 1} / {steps.length - 1}</span>
          </div>
          <div className="mt-2 h-1 rounded-full bg-stone-200">
            <div className="h-1 rounded-full bg-accent transition-all" style={{ width: `${((i + 1) / (steps.length - 1)) * 100}%` }} />
          </div>
        </div>
      )}

      {step.kind === "name" && (
        <form className="card space-y-4" onSubmit={(e) => { e.preventDefault(); if (name.trim()) next(); }}>
          <h1 className="text-2xl font-semibold tracking-tight">Hi! What should we call you?</h1>
          <p className="text-sm text-muted">Takes about 5 minutes. No right or wrong answers. We just want to see how you learn.</p>
          <input
            autoFocus
            aria-label="Your name"
            className="w-full rounded-xl border border-line px-4 py-3 outline-none focus:border-accent"
            placeholder="Your first name"
            maxLength={60}
            value={name}
            onChange={(e) => setName(e.target.value)}
          />
          <button className="btn-primary" disabled={!name.trim()}>Continue</button>
        </form>
      )}

      {step.kind === "question" && (
        <div className="card space-y-4">
          {step.q.topic && <p className="eyebrow">{step.q.topic}</p>}
          <h1 className="text-xl font-semibold tracking-tight">{step.q.text}</h1>
          <div className="space-y-2">
            {step.q.options.map((o, idx) => (
              <button
                key={idx}
                type="button"
                className="choice"
                aria-pressed={answers[step.q.id] === idx}
                onClick={() => { setAnswers((a) => ({ ...a, [step.q.id]: idx })); next(); }}
              >
                {o.label}
              </button>
            ))}
          </div>
          {i > 1 && <button type="button" className="text-sm text-muted hover:text-ink" onClick={() => setI(i - 1)}>← Back</button>}
        </div>
      )}

      {step.kind === "code" && (
        <div className="card space-y-4">
          <p className="eyebrow">Last one: a tiny coding task</p>
          <h1 className="text-xl font-semibold tracking-tight">{data.coding_task.prompt}</h1>
          <p className="text-sm text-muted">Never coded before? No problem. Put the text inside the brackets in quotes. Try it, or skip.</p>
          <CodeRunner
            harness={harness}
            starter={data.coding_task.starter}
            tests={data.coding_task.tests}
            onCheck={(r, attempts, seconds) => { if (r.ok) setCoding({ attempts, seconds }); }}
          />
          {error && <ErrorBox message={error} />}
          <div className="flex gap-2 border-t border-line pt-4">
            <button className="btn-primary" disabled={submitting} onClick={() => submit(coding)}>
              {submitting ? "Building your profile…" : coding ? "See my learning style" : "Skip and see my learning style"}
            </button>
          </div>
        </div>
      )}

      {step.kind === "done" && learner && (
        <div className="space-y-6">
          <div>
            <p className="eyebrow">Nice to meet you, {learner.name}</p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight">Here’s how we’ll teach you</h1>
          </div>
          <ProfileCard learner={learner} />
          <button className="btn-primary px-6 py-3 text-base" onClick={() => router.push("/learn")}>Start learning</button>
        </div>
      )}
    </div>
  );
}

function ErrorBox({ message }: { message: string }) {
  return <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{message}</p>;
}
