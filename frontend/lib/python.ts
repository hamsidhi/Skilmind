// Runs learner code in a Web Worker with Pyodide (Python compiled to WebAssembly). No server round-trip.
export type RunResult = { ok: boolean; stage: "run" | "test"; output: string; error: string };

const RUN_TIMEOUT_MS = 5000;
const BOOT_TIMEOUT_MS = 60000;

let worker: Worker | null = null;
let booted: Promise<void> | null = null;
let seq = 0;

function start(): Promise<void> {
  worker = new Worker("/pyworker.js");
  const w = worker;
  booted = new Promise<void>((resolve, reject) => {
    const timer = setTimeout(() => reject(new Error("Python took too long to load. Check your internet connection and try again.")), BOOT_TIMEOUT_MS);
    const onMsg = (e: MessageEvent) => {
      if (e.data?.type === "ready") { clearTimeout(timer); w.removeEventListener("message", onMsg); resolve(); }
      if (e.data?.type === "failed") { clearTimeout(timer); reject(new Error("Could not load Python: " + e.data.error)); }
    };
    w.addEventListener("message", onMsg);
    w.addEventListener("error", () => { clearTimeout(timer); reject(new Error("Could not download the Python runtime. Check your internet connection.")); });
  }).catch((e) => {
    reset();
    throw e;
  });
  return booted;
}

function reset() {
  worker?.terminate();
  worker = null;
  booted = null;
}

export function loadPython(): Promise<void> {
  return booted ?? start();
}

export async function runPython(harness: string, code: string, tests = ""): Promise<RunResult> {
  await loadPython();
  const w = worker!;
  const id = ++seq;
  return new Promise<RunResult>((resolve, reject) => {
    const timer = setTimeout(() => {
      w.removeEventListener("message", onMsg);
      reset(); // kill the stuck interpreter; the next run boots a fresh one
      resolve({ ok: false, stage: tests ? "test" : "run", output: "", error: `Your code ran for more than ${RUN_TIMEOUT_MS / 1000} seconds and was stopped. Check for a loop that never ends.` });
    }, RUN_TIMEOUT_MS);
    const onMsg = (e: MessageEvent) => {
      if (e.data?.id !== id) return;
      clearTimeout(timer);
      w.removeEventListener("message", onMsg);
      if (e.data.error) reject(new Error(e.data.error));
      else resolve(e.data.result as RunResult);
    };
    w.addEventListener("message", onMsg);
    w.postMessage({ id, harness, code, tests });
  });
}
