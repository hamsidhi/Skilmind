"use client";
import { useEffect, useRef, useState } from "react";
import { runPython, type RunResult } from "@/lib/python";

type Props = {
  harness: string;
  starter: string;
  tests: string;
  onCheck?: (r: RunResult, attempts: number, seconds: number) => void;
  onCode?: (code: string) => void;
  checkLabel?: string;
};

export default function CodeRunner({ harness, starter, tests, onCheck, onCode, checkLabel = "Check my answer" }: Props) {
  const [code, setCodeState] = useState(starter);
  const setCode = (c: string) => { setCodeState(c); onCode?.(c); };
  const [result, setResult] = useState<RunResult | null>(null);
  const [busy, setBusy] = useState<"run" | "check" | null>(null);
  const [loadError, setLoadError] = useState("");
  const attempts = useRef(0);
  const started = useRef(0);
  useEffect(() => { started.current = Date.now(); }, []);

  async function go(kind: "run" | "check") {
    setBusy(kind);
    setLoadError("");
    try {
      const r = await runPython(harness, code, kind === "check" ? tests : "");
      setResult(r);
      if (kind === "check") {
        attempts.current += 1;
        onCheck?.(r, attempts.current, (Date.now() - started.current) / 1000);
      }
    } catch (e) {
      setLoadError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(null);
    }
  }

  function onKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    const t = e.currentTarget;
    if (e.key === "Tab" && !e.shiftKey) {
      e.preventDefault();
      const { selectionStart: s, selectionEnd: end } = t;
      const next = code.slice(0, s) + "    " + code.slice(end);
      setCode(next);
      requestAnimationFrame(() => t.setSelectionRange(s + 4, s + 4));
    } else if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      e.preventDefault();
      go("check");
    }
  }

  return (
    <div className="space-y-3">
      <div className="overflow-hidden rounded-xl border border-stone-800 bg-stone-900">
        <div className="flex items-center justify-between border-b border-stone-800 px-4 py-2 text-xs text-stone-400">
          <span className="font-mono">your_code.py</span>
          <button type="button" className="hover:text-stone-200" onClick={() => { setCode(starter); setResult(null); }}>
            Reset
          </button>
        </div>
        <textarea
          aria-label="Python code editor"
          value={code}
          onChange={(e) => setCode(e.target.value)}
          onKeyDown={onKeyDown}
          spellCheck={false}
          autoCapitalize="off"
          autoCorrect="off"
          rows={Math.max(6, code.split("\n").length + 1)}
          className="block w-full resize-y bg-transparent p-4 font-mono text-[14px] leading-6 text-stone-100 outline-none"
        />
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <button type="button" className="btn-ghost" disabled={!!busy} onClick={() => go("run")}>
          {busy === "run" ? "Running…" : "Run"}
        </button>
        {onCheck && (
          <button type="button" className="btn-primary" disabled={!!busy} onClick={() => go("check")}>
            {busy === "check" ? "Checking…" : checkLabel}
          </button>
        )}
        <span className="text-xs text-muted">Ctrl + Enter to check · first run downloads Python (~10 s)</span>
      </div>
      {loadError && <p role="alert" className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{loadError}</p>}
      {result && (
        <div aria-live="polite" className="space-y-2">
          {result.output && (
            <pre className="overflow-x-auto rounded-xl border border-line bg-white p-4 font-mono text-[13px] leading-6">{result.output}</pre>
          )}
          {result.error ? (
            <p className="rounded-xl bg-bad-soft px-4 py-3 text-sm text-bad">{result.error}</p>
          ) : result.stage === "test" ? (
            <p className="rounded-xl bg-good-soft px-4 py-3 text-sm font-medium text-good">{checkLabel === "Check my answer" ? "Correct! All checks passed." : "Sample test passed. Hidden tests run when you submit."}</p>
          ) : (
            !result.output && <p className="text-sm text-muted">Ran with no output.</p>
          )}
        </div>
      )}
    </div>
  );
}
