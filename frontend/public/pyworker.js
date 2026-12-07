// Runs learner Python off the main thread so an infinite loop can't freeze the page.
// The page terminates this worker on timeout and starts a fresh one.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.26.4/full/pyodide.js");

const ready = loadPyodide().then((py) => {
  // No interactive stdin in the browser: make input() fail with a clear message.
  py.runPython(
    "import builtins\n" +
    "def _no_input(*a, **k):\n" +
    "    raise RuntimeError('input() is not available here; pass values as function arguments instead')\n" +
    "builtins.input = _no_input\n"
  );
  return py;
});
let harnessLoaded = "";

self.onmessage = async ({ data }) => {
  const { id, harness, code, tests } = data;
  try {
    const py = await ready;
    if (harnessLoaded !== harness) {
      py.runPython(harness);
      harnessLoaded = harness;
    }
    const proxy = py.globals.get("skillmind_run")(code, tests);
    const result = proxy.toJs({ dict_converter: Object.fromEntries });
    proxy.destroy();
    self.postMessage({ id, result });
  } catch (e) {
    self.postMessage({ id, error: String(e && e.message ? e.message : e) });
  }
};
self.postMessage({ type: "booting" });
ready.then(() => self.postMessage({ type: "ready" }), (e) => self.postMessage({ type: "failed", error: String(e) }));
