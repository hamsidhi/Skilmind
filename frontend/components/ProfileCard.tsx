import type { Learner } from "@/lib/api";

const DIMS: { key: keyof Learner["dims"]; left: string; right: string }[] = [
  { key: "approach", left: "Theory first", right: "Practice first" },
  { key: "pace", left: "Slow & deep", right: "Fast & concise" },
  { key: "abstraction", left: "Analogies", right: "Formal rules" },
  { key: "session", left: "Micro-sessions", right: "Long sessions" },
];

export default function ProfileCard({ learner }: { learner: Learner }) {
  return (
    <div className="card">
      <p className="eyebrow">Your learning style</p>
      <h2 className="mt-2 text-2xl font-semibold tracking-tight">{learner.persona.label}</h2>
      <p className="mt-1 text-sm leading-6 text-muted">{learner.persona.blurb}</p>
      <dl className="mt-5 space-y-4">
        {DIMS.map((d) => {
          const v = learner.dims[d.key];
          return (
            <div key={d.key}>
              <dt className="sr-only">{d.left} to {d.right}</dt>
              <dd>
                <div className="flex justify-between text-xs text-muted">
                  <span className={v < 0.5 ? "font-medium text-ink" : ""}>{d.left}</span>
                  <span className={v >= 0.5 ? "font-medium text-ink" : ""}>{d.right}</span>
                </div>
                <div className="relative mt-1.5 h-1.5 rounded-full bg-stone-200" role="meter" aria-valuemin={0} aria-valuemax={100} aria-valuenow={Math.round(v * 100)} aria-label={`${d.left} to ${d.right}`}>
                  <span className="absolute top-1/2 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white bg-accent shadow" style={{ left: `${v * 100}%` }} />
                </div>
              </dd>
            </div>
          );
        })}
      </dl>
      <p className="mt-5 text-xs leading-5 text-muted">This keeps adjusting as you learn: what you skip, retry and ask to re-explain all count.</p>
    </div>
  );
}
