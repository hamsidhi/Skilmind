"use client";
import { useState } from "react";
import { post } from "@/lib/api";

/** "Was this lesson helpful?" — goes to the admin dashboard so weak lessons can be fixed. */
export default function FeedbackBox({ learnerId, conceptId }: { learnerId: string; conceptId: string }) {
  const [helpful, setHelpful] = useState<boolean | null>(null);
  const [comment, setComment] = useState("");
  const [state, setState] = useState<"idle" | "sending" | "sent" | "error">("idle");

  async function send(h: boolean, text = "") {
    setState("sending");
    try {
      await post(`/api/learners/${learnerId}/concepts/${conceptId}/feedback`, { helpful: h, comment: text });
      setState("sent");
    } catch {
      setState("error");
    }
  }

  if (state === "sent") return <p className="text-center text-sm text-muted">Thanks! Your feedback helps us improve this lesson.</p>;
  return (
    <div className="card space-y-3 text-sm">
      <div className="flex flex-wrap items-center gap-3">
        <span className="font-medium">Was this lesson helpful?</span>
        <button type="button" aria-pressed={helpful === true} className={`btn-ghost ${helpful === true ? "border-good" : ""}`}
          onClick={() => { setHelpful(true); send(true); }}>👍 Yes</button>
        <button type="button" aria-pressed={helpful === false} className={`btn-ghost ${helpful === false ? "border-bad" : ""}`}
          onClick={() => setHelpful(false)}>👎 Not really</button>
      </div>
      {helpful === false && (
        <form className="space-y-2" onSubmit={(e) => { e.preventDefault(); send(false, comment); }}>
          <label htmlFor={`fb-${conceptId}`} className="block text-muted">What was confusing or missing? (optional)</label>
          <textarea id={`fb-${conceptId}`} rows={3} maxLength={1000} value={comment} onChange={(e) => setComment(e.target.value)}
            className="w-full rounded-xl border border-line p-3 outline-none focus:border-accent" />
          <button className="btn-primary" disabled={state === "sending"}>{state === "sending" ? "Sending…" : "Send feedback"}</button>
        </form>
      )}
      {state === "error" && <p role="alert" className="text-bad">Couldn’t send. Please try again.</p>}
    </div>
  );
}
