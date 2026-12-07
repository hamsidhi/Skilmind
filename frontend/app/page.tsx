import Link from "next/link";

const steps = [
  { t: "5-minute check-in", d: "A few questions and two tiny tasks show us how you learn best." },
  { t: "Lessons in your style", d: "Problem-first or idea-first, quick or step-by-step. Same content, taught your way." },
  { t: "Practice in the browser", d: "Write real Python right on the page. It's checked instantly, nothing to install." },
  { t: "Mastery, not just views", d: "You move on when you can actually do it, not when a video ends." },
];

export default function Home() {
  return (
    <div className="space-y-16">
      <section className="max-w-2xl pt-6">
        <p className="eyebrow">Python Foundations · 9 modules · Verified certificate</p>
        <h1 className="mt-3 text-4xl font-semibold leading-tight tracking-tight sm:text-5xl">
          Everyone learns differently. <span className="text-accent">Your course should too.</span>
        </h1>
        <p className="mt-5 text-lg leading-8 text-muted">
          SkillMind keeps the syllabus and the certificate standard the same for everyone, and changes how each lesson
          is taught to match the way you learn.
        </p>
        <div className="mt-8 flex flex-wrap gap-3">
          <Link href="/onboarding" className="btn-primary px-6 py-3 text-base">Find my learning style</Link>
          <Link href="/learn" className="btn-ghost px-6 py-3 text-base">Continue learning</Link>
        </div>
      </section>
      <section className="grid gap-4 sm:grid-cols-2">
        {steps.map((s, i) => (
          <div key={s.t} className="card">
            <p className="font-mono text-xs text-muted">0{i + 1}</p>
            <h2 className="mt-2 font-semibold">{s.t}</h2>
            <p className="mt-1 text-sm leading-6 text-muted">{s.d}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
