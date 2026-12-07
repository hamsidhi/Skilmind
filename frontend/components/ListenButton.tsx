"use client";
import { useEffect, useState } from "react";

// Voice tutor: reads the lesson aloud with the browser's built-in text-to-speech (free, no server cost).
function toSpeech(md: string) {
  return md
    .replace(/```[\s\S]*?```/g, " (see the code example on screen) ")
    .replace(/`([^`]+)`/g, "$1")
    .replace(/[#*_>]/g, "")
    .replace(/\n+/g, ". ");
}

export default function ListenButton({ markdown, onStart }: { markdown: string; onStart?: () => void }) {
  const [speaking, setSpeaking] = useState(false);
  const supported = typeof window !== "undefined" && "speechSynthesis" in window;
  useEffect(() => () => { if (supported) speechSynthesis.cancel(); }, [supported, markdown]);
  if (!supported) return null;

  function toggle() {
    if (speaking) { speechSynthesis.cancel(); setSpeaking(false); return; }
    const u = new SpeechSynthesisUtterance(toSpeech(markdown));
    const voices = speechSynthesis.getVoices();
    u.voice = voices.find((v) => v.lang === "en-IN") ?? voices.find((v) => v.lang.startsWith("en")) ?? null;
    u.rate = 0.98;
    u.onend = () => setSpeaking(false);
    u.onerror = () => setSpeaking(false);
    speechSynthesis.cancel();
    speechSynthesis.speak(u);
    setSpeaking(true);
    onStart?.();
  }

  return (
    <button type="button" onClick={toggle} className="text-sm font-medium text-accent hover:underline" aria-pressed={speaking}>
      {speaking ? "■ Stop listening" : "▶ Listen to this lesson"}
    </button>
  );
}
