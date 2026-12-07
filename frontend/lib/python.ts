// Runs learner code in the browser with Pyodide (Python compiled to WebAssembly). No server round-trip.
const PYODIDE_VERSION = "0.26.4";
const BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

export type RunResult = { ok: boolean; stage: "run" | "test"; output: string; error: string };

type Py = {
  runPython: (code: string) => unknown;
  globals: { get: (name: string) => (...args: unknown[]) => { toJs: (o: object) => unknown; destroy?: () => void } };
};

let ready: Promise<Py> | null = null;
let harnessLoaded = "";

function loadScript(src: string) {
  return new Promise<void>((resolve, reject) => {
    const s = document.createElement("script");
    s.src = src;
    s.onload = () => resolve();
    s.onerror = () => reject(new Error("Could not download the Python runtime. Check your internet connection."));
    document.head.appendChild(s);
  });
}

export function loadPython(): Promise<Py> {
  ready ??= (async () => {
    const w = window as unknown as { loadPyodide?: (o: object) => Promise<Py> };
    if (!w.loadPyodide) await loadScript(BASE + "pyodide.js");
    return w.loadPyodide!({ indexURL: BASE });
  })().catch((e) => {
    ready = null; // let the next click retry
    throw e;
  });
  return ready;
}

// shortcut: runs on the main thread, so an infinite loop freezes the tab; move to a Web Worker before loops are taught (module 4).
export async function runPython(harness: string, code: string, tests = ""): Promise<RunResult> {
  const py = await loadPython();
  if (harnessLoaded !== harness) {
    py.runPython(harness);
    harnessLoaded = harness;
  }
  const fn = py.globals.get("skillmind_run");
  const proxy = fn(code, tests);
  const map = proxy.toJs({ dict_converter: Object.fromEntries }) as RunResult;
  proxy.destroy?.();
  return map;
}
