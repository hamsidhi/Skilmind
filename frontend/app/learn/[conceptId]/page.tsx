"use client";
import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import Markdown from "react-markdown";
import CodeRunner from "@/components/CodeRunner";
import FeedbackBox from "@/components/FeedbackBox";
import ListenButton from "@/components/ListenButton";
import {
  allConcepts, api, getCourse, learnerId, MASTERED, post,
  type Concept, type Course, type Learner, type Lesson, type QuizResult,
} from "@/lib/api";
import type { RunResult } from "@/lib/python";

const STYLE_TEXT: Record<string, string> = {
  practice_first: "Problem first", theory_first: "Idea first",
  concise: "Concise", step_by_step: "Step by step",
  analogy: "With analogies", formal: "Formal",
  short: "Micro-lesson", full: "Full lesson",
};

export default function ConceptPage() {
  const { conceptId } = useParams<{ conceptId: string }>();
  const router = useRouter();
  const lid = useRef<string | null>(null);
  const [course, setCourse] = useState<Course | null>(null);
  const [learner, setLearner] = useState<Learner | null>(null);
  const [lesson, setLesson] = useState<Lesson | null>(null);
  const [variant, setVariant] = useState(0);
  const [loadingLesson, setLoadingLesson] = useState(true);
  const [error, setError] = useState("");
  const [quiz, setQuiz] = useState<Record<number, { choice: number; res: QuizResult }>>({});
  const [exerciseDone, setExerciseDone] = useState(false);
  const practiceRef = useRef<HTMLElement>(null);
  const jumped = useRef(false);

  useEffect(() => {
    lid.current = learnerId.get();
    if (!lid.current) { router.replace("/onboarding"); return; }
    Promise.all([getCourse(), api<Learner>(`/api/learners/${lid.current}`)])
      .then(([c, l]) => { setCourse(c); setLearner(l); })
      .catch((e) => setError(e.message));
  }, [router]);

  useEffect(() => {
    if (!lid.current) return;
    setLoadingLesson(true);
    api<Lesson>(`/api/learners/${lid.current}/lessons/${conceptId}?variant=${variant}`)
      .then(setLesson)
      .catch((e) => setError(e.message))
      .finally(() => setLoadingLesson(false));
  }, [conceptId, variant]);

  if (error) return (
    <div className="mx-auto max-w-lg space-y-3">
      <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>
      <Link href="/learn" className="btn-ghost">← Back to my course</Link>
    </div>
  );
  if (!course || !learner) return <p className="text-muted">Loading…</p>;

  const concepts = allConcepts(course);
  const idx = concepts.findIndex((c) => c.id === conceptId);
  const concept: Concept | undefined = concepts[idx];
  if (!concept) return <p>Concept not found. <Link className="text-accent" href="/learn">Back</Link></p>;
  const nextConcept = concepts[idx + 1];
  const mastery = learner.mastery[concept.id] ?? 0;
  const mastered = mastery >= MASTERED;

  async function onCheck(r: RunResult, attempts: number, seconds: number) {
    if (exerciseDone) return;
    if (!r.ok && attempts !== 3) return; // report a pass, or the struggle signal once at 3 failed tries
    try {
      const res = await post<{ mastery: number; learner: Learner }>(
        `/api/learners/${lid.current}/concepts/${concept!.id}/exercise`, { passed: r.ok, attempts, seconds });
      setLearner(res.learner);
      if (r.ok) setExerciseDone(true);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  async function answer(q: number, choice: number) {
    if (quiz[q]) return;
    try {
      const res = await post<QuizResult>(`/api/learners/${lid.current}/concepts/${concept!.id}/quiz`, { question: q, choice });
      setQuiz((s) => ({ ...s, [q]: { choice, res } }));
      setLearner(res.learner);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  function jumpToPractice() {
    practiceRef.current?.scrollIntoView({ behavior: "smooth" });
    if (!jumped.current && lid.current) {
      jumped.current = true;
      post(`/api/learners/${lid.current}/events`, { type: "jumped_to_practice", concept_id: concept!.id }).catch(() => {});
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <div>
        <Link href="/learn" className="text-sm text-muted hover:text-ink">← My course</Link>
        <p className="eyebrow mt-4">Concept {idx + 1} of {concepts.length}</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">{concept.title}</h1>
        <div className="mt-3 flex items-center gap-3">
          <div className="h-2 w-40 rounded-full bg-stone-200" role="meter" aria-label="Mastery" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(mastery * 100)}>
            <div className={`h-2 rounded-full transition-all ${mastered ? "bg-good" : "bg-accent"}`} style={{ width: `${mastery * 100}%` }} />
          </div>
          <span className="text-xs text-muted">{mastered ? "Mastered" : `Mastery ${Math.round(mastery * 100)}%`}</span>
        </div>
      </div>

      <article className="card">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-3 border-b border-line pb-4">
          <div className="flex flex-wrap gap-1.5">
            {lesson && Object.values(lesson.style).map((s) => (
              <span key={s} className="rounded-full bg-accent-soft px-2.5 py-1 text-xs font-medium text-accent">{STYLE_TEXT[s] ?? s}</span>
            ))}
            {lesson?.source === "ai" && <span className="rounded-full bg-stone-100 px-2.5 py-1 text-xs text-muted">AI tutor</span>}
          </div>
          <div className="flex items-center gap-4">
            {lesson && !loadingLesson && (
              <ListenButton markdown={lesson.markdown}
                onStart={() => post(`/api/learners/${lid.current}/events`, { type: "listened", concept_id: concept.id }).catch(() => {})} />
            )}
            <button type="button" className="text-sm font-medium text-accent hover:underline" onClick={jumpToPractice}>Skip to practice ↓</button>
          </div>
        </div>
        {loadingLesson || !lesson ? (
          <div className="space-y-3" aria-busy="true">
            {[80, 95, 60, 90, 70].map((w, i) => <div key={i} className="h-4 animate-pulse rounded bg-stone-100" style={{ width: `${w}%` }} />)}
            <p className="text-sm text-muted">Preparing your lesson…</p>
          </div>
        ) : (
          <>
            {learner.language === "hinglish" && lesson.language !== "hinglish" && (
              <p className="mb-4 rounded-xl bg-stone-100 px-4 py-2 text-xs text-muted">Hinglish lessons need the AI tutor, which isn’t switched on yet. Showing English for now.</p>
            )}
            <div className="lesson"><Markdown>{lesson.markdown}</Markdown></div>
          </>
        )}
        <div className="mt-6 flex flex-wrap items-center gap-3 border-t border-line pt-4">
          <span className="text-sm text-muted">Didn’t click?</span>
          <button type="button" className="btn-ghost" disabled={loadingLesson} onClick={() => setVariant((v) => v + 1)}>
            Explain it differently
          </button>
        </div>
      </article>

      <section ref={practiceRef} className="card scroll-mt-6 space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold">Practice</h2>
          {exerciseDone && <span className="text-sm font-medium text-good">✓ Done</span>}
        </div>
        <div className="lesson"><Markdown>{concept.exercise.prompt}</Markdown></div>
        <CodeRunner key={concept.id} harness={course.harness} starter={concept.exercise.starter} tests={concept.exercise.tests} onCheck={onCheck} />
      </section>

      <section className="card space-y-6">
        <h2 className="text-lg font-semibold">Quick check</h2>
        {concept.quiz.map((q, qi) => {
          const a = quiz[qi];
          return (
            <fieldset key={qi} className="space-y-2">
              <legend className="mb-2 font-medium">{qi + 1}. {q.q}</legend>
              {q.options.map((o, oi) => {
                const state = !a ? "" : oi === a.res.answer ? "border-good bg-good-soft" : oi === a.choice ? "border-bad bg-bad-soft" : "opacity-60";
                return (
                  <button key={oi} type="button" disabled={!!a} className={`choice ${state} disabled:cursor-default`} onClick={() => answer(qi, oi)}>
                    {o}
                  </button>
                );
              })}
              {a && (
                <p className={`text-sm ${a.res.correct ? "text-good" : "text-bad"}`}>
                  <strong>{a.res.correct ? "Correct." : "Not quite."}</strong> {a.res.why}
                </p>
              )}
            </fieldset>
          );
        })}
      </section>

      {mastered ? (
        <div className="card flex flex-wrap items-center justify-between gap-4 border-good bg-good-soft">
          <div>
            <p className="font-semibold text-good">Concept mastered!</p>
            <p className="text-sm">{nextConcept ? `Up next: ${nextConcept.title}` : "You’ve mastered every concept. Time for the final exam!"}</p>
          </div>
          <Link href={nextConcept ? `/learn/${nextConcept.id}` : "/exam"} className="btn-primary">
            {nextConcept ? "Next concept →" : "Take the final exam →"}
          </Link>
        </div>
      ) : (
        <p className="text-center text-sm text-muted">Solve the practice task and answer the quick check to master this concept.</p>
      )}
      <FeedbackBox key={concept.id} learnerId={learner.id} conceptId={concept.id} />
    </div>
  );
}
