"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import Markdown from "react-markdown";
import CodeRunner from "@/components/CodeRunner";
import Mic from "@/components/Mic";
import { api, getCourse, learnerId, post, type ExamInfo, type ExamResult } from "@/lib/api";

export default function ExamPage() {
  const router = useRouter();
  const [lid, setLid] = useState<string | null>(null);
  const [exam, setExam] = useState<ExamInfo | null>(null);
  const [harness, setHarness] = useState("");
  const [code, setCode] = useState<Record<string, string>>({});
  const [explain, setExplain] = useState<Record<string, string>>({});
  const [result, setResult] = useState<ExamResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      const id = learnerId.get();
      if (!id) return router.replace("/login");
      setLid(id);
      try {
        const [e, c] = await Promise.all([api<ExamInfo>(`/api/learners/${id}/exam`), getCourse()]);
        setExam(e);
        setHarness(c.harness);
        setCode(Object.fromEntries(e.problems.map((p) => [p.id, p.starter])));
      } catch (err) {
        setError(err instanceof Error ? err.message : String(err));
      }
    })();
  }, [router]);

  if (error && !exam) return <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>;
  if (!exam) return <p className="text-muted">Loading…</p>;
  if (!exam.eligible) return (
    <div className="card mx-auto max-w-lg space-y-3 text-center">
      <h1 className="text-xl font-semibold">The certification exam unlocks after you master every concept</h1>
      <Link href="/learn" className="btn-primary">Back to my course</Link>
    </div>
  );

  const ready = exam.problems.every((p) => (explain[p.id] ?? "").trim().split(/\s+/).length >= 10);

  async function submit() {
    setBusy(true);
    setError("");
    try {
      const answers = Object.fromEntries(exam!.problems.map((p) => [p.id, { code: code[p.id], explanation: explain[p.id] ?? "" }]));
      const r = await post<ExamResult>(`/api/learners/${lid}/exam`, { answers });
      setResult(r);
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <div>
        <Link href="/learn" className="text-sm text-muted hover:text-ink">← My course</Link>
        <p className="eyebrow mt-4">Certification exam</p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">Python Foundations: final exam</h1>
        <p className="mt-2 text-sm leading-6 text-muted">
          Three problems that combine everything you learned. Everyone gets the same exam: your code is checked on our server
          against hidden tests, and in a short viva you explain each solution in your own words (English or Hinglish, typed or spoken).
          You need every problem to pass its tests and a viva score of {exam.viva_pass_score}/10 or more. You can retry.
        </p>
      </div>

      {result && (
        <div className={`card space-y-4 ${result.passed ? "border-good bg-good-soft" : "border-bad bg-bad-soft"}`} aria-live="polite">
          <h2 className={`text-xl font-semibold ${result.passed ? "text-good" : "text-bad"}`}>
            {result.passed ? "You passed! Your certificate is ready." : "Not yet. Here's what to fix."}
          </h2>
          <ul className="space-y-3 text-sm">
            {result.problems.map((p) => (
              <li key={p.id} className="rounded-xl bg-white p-4">
                <p className="font-medium">{p.passed ? "✓" : "✗"} {p.title}</p>
                <p className="mt-1">Code: {p.code_passed ? "all hidden tests passed" : <span className="text-bad">{p.code_error}</span>}</p>
                <p className="mt-1">Viva: {p.viva_score}/10 {p.viva_method === "auto" && <span className="text-muted">(auto-scored)</span>}. {p.viva_feedback}</p>
              </li>
            ))}
          </ul>
          {result.passed && result.certificate_id && (
            <Link href={`/certificate/${result.certificate_id}`} className="btn-primary">View my certificate →</Link>
          )}
        </div>
      )}

      {exam.problems.map((p, i) => (
        <section key={p.id} className="card space-y-4">
          <p className="eyebrow">Problem {i + 1} of {exam.problems.length}</p>
          <h2 className="text-lg font-semibold">{p.title}</h2>
          <div className="lesson"><Markdown>{p.prompt}</Markdown></div>
          <CodeRunner harness={harness} starter={p.starter} tests={p.sample_tests} checkLabel="Run sample test"
            onCode={(c) => setCode((s) => ({ ...s, [p.id]: c }))} onCheck={() => {}} />
          <div className="space-y-2 border-t border-line pt-4">
            <label htmlFor={`viva-${p.id}`} className="block font-medium">Viva: {p.viva}</label>
            <textarea id={`viva-${p.id}`} rows={4} className="w-full rounded-xl border border-line p-3 text-[15px] outline-none focus:border-accent"
              placeholder="Explain in your own words…" value={explain[p.id] ?? ""}
              onChange={(e) => setExplain((s) => ({ ...s, [p.id]: e.target.value }))} />
            <Mic onText={(t) => setExplain((s) => ({ ...s, [p.id]: ((s[p.id] ?? "") + " " + t).trim() }))} />
          </div>
        </section>
      ))}

      {error && <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{error}</p>}
      <div className="flex flex-wrap items-center gap-3">
        <button className="btn-primary px-6 py-3 text-base" disabled={busy || !ready} onClick={submit}>
          {busy ? "Grading on the server…" : "Submit exam"}
        </button>
        {!ready && <span className="text-sm text-muted">Write at least 10 words for each viva answer.</span>}
      </div>
    </div>
  );
}
