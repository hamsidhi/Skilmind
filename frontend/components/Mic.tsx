"use client";
import { useRef, useState } from "react";

// Browser speech-to-text (Chrome/Edge). Appends what the learner says to the text box; hidden where unsupported.
type Rec = { lang: string; continuous: boolean; interimResults: boolean; start(): void; stop(): void;
  onresult: ((e: { resultIndex: number; results: ArrayLike<{ 0: { transcript: string }; isFinal: boolean }> }) => void) | null;
  onend: (() => void) | null; onerror: (() => void) | null };

export default function Mic({ onText, lang = "en-IN" }: { onText: (t: string) => void; lang?: string }) {
  const [on, setOn] = useState(false);
  const rec = useRef<Rec | null>(null);
  const w = typeof window === "undefined" ? null : (window as unknown as { SpeechRecognition?: new () => Rec; webkitSpeechRecognition?: new () => Rec });
  const Ctor = w?.SpeechRecognition ?? w?.webkitSpeechRecognition;
  if (!Ctor) return null;

  function toggle() {
    if (on) { rec.current?.stop(); return; }
    const r = new Ctor!();
    r.lang = lang;
    r.continuous = true;
    r.interimResults = false;
    r.onresult = (e) => {
      for (let i = e.resultIndex; i < e.results.length; i++) if (e.results[i].isFinal) onText(e.results[i][0].transcript.trim());
    };
    r.onend = () => setOn(false);
    r.onerror = () => setOn(false);
    rec.current = r;
    r.start();
    setOn(true);
  }

  return (
    <button type="button" onClick={toggle} className="btn-ghost" aria-pressed={on}>
      <span aria-hidden className={`h-2 w-2 rounded-full ${on ? "animate-pulse bg-bad" : "bg-stone-400"}`} />
      {on ? "Listening… tap to stop" : "Speak your answer"}
    </button>
  );
}
