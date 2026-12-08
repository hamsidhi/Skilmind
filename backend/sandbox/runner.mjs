// Exam grader inside Deno + Pyodide (WebAssembly). Deno is started with no permissions except reading
// the Pyodide files, so learner code has no network, no file writes, no env and no subprocesses.
import { loadPyodide } from "./node_modules/pyodide/pyodide.mjs";

const write = Deno.stdout.writeSync.bind(Deno.stdout); // captured before learner code runs
const enc = new TextEncoder();
const input = JSON.parse(await new Response(Deno.stdin.readable).text());

const py = await loadPyodide({
  indexURL: input.index_dir, // plain OS path from the grader; must match --allow-read
  stdout: () => {}, stderr: () => {},
});
py.runPython(input.harness);
const res = py.globals.get(input.fn)(input.code, input.tests).toJs({ dict_converter: Object.fromEntries });
write(enc.encode("\x00RESULT" + JSON.stringify(res)));
