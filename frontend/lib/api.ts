export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8010";

export type Dims = { approach: number; pace: number; abstraction: number; session: number };
export type Style = { order: string; depth: string; explain: string; length: string };
export type Learner = {
  id: string;
  name: string;
  email: string | null;
  language: "en" | "hinglish";
  public_profile: boolean;
  certificate_id: string | null;
  dims: Dims;
  motivation: string;
  persona: { label: string; blurb: string };
  style: Style;
  mastery: Record<string, number>;
  next_concept: string | null;
  completed: boolean;
  email_verified: boolean;
  is_admin: boolean;
};
export type Exercise = { prompt: string; starter: string; tests: string };
export type Concept = {
  id: string;
  title: string;
  objectives: string[];
  exercise: Exercise;
  quiz: { q: string; options: string[] }[];
};
export type Course = { id: string; title: string; harness: string; modules: { id: string; title: string; concepts: Concept[] }[] };
export type Option = { label: string };
export type Question = { id: string; text: string; topic?: string; options: Option[] };
export type Onboarding = {
  questions: Question[];
  explanation_pick: Question;
  order_pick: Question;
  coding_task: Exercise;
};
export type Lesson = { concept_id: string; title: string; markdown: string; style: Style; source: "ai" | "offline"; variant: number; language: string };
export type Session = { token: string; learner: Learner; dev_link?: string | null };
export type DevLink = { ok: boolean; dev_link: string | null };
export type ExamProblem = { id: string; title: string; prompt: string; starter: string; sample_tests: string; viva: string };
export type ExamInfo = { eligible: boolean; attempts: number; certificate_id: string | null; viva_pass_score: number; problems: ExamProblem[] };
export type ExamResult = {
  passed: boolean;
  certificate_id: string | null;
  problems: { id: string; title: string; code_passed: boolean; code_error: string; viva_score: number; viva_feedback: string; viva_method: "ai" | "auto"; passed: boolean }[];
};
export type Credential = {
  id: string;
  validFrom: string;
  name: string;
  issuer: { id: string; name: string };
  credentialSubject: { name: string; learningStyle: string; skillTranscript: { module: string; masteryPercent: number }[]; achievement: { name: string; description: string; criteria: { narrative: string } } };
  proof: { type: string; cryptosuite: string; verificationMethod: string; proofValue: string };
};
export type CertificateView = { credential: Credential; verified: boolean; reason: string };
export type TalentEntry = { certificate_id: string; name: string; learning_style: string; issued: string; skills: { module: string; masteryPercent: number }[] };
export type AdminOverview = {
  totals: { learners: number; verified: number; finished_course: number; exam_attempts: number; certified: number; feedback: number };
  personas: { persona: string; learners: number; certified: number; avg_mastered: number }[];
  concepts: { id: string; title: string; reached: number; mastered: number; views: number; exercise_fails: number; quiz_wrong: number; explain_differently: number; helpful: number; not_helpful: number }[];
  learners: { id: string; name: string; email: string; persona: string; motivation: string; verified: boolean; mastered: number; total: number; exam_attempts: number; certified: boolean; joined: string; last_active: string }[];
  feedback: { concept: string; helpful: boolean; comment: string; name: string; when: string }[];
};
export type QuizResult = { correct: boolean; answer: number; why: string; mastery: number; learner: Learner };

export const MASTERED = 0.8;

export class ApiError extends Error {
  constructor(public status: number, message: string) {
    super(message);
  }
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...(session.token() ? { Authorization: `Bearer ${session.token()}` } : {}),
        ...(init?.headers ?? {}),
      },
    });
  } catch {
    throw new ApiError(0, "Can't reach the SkillMind server. Is the backend running on " + API + "?");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    if (res.status === 401 && session.token()) session.clear(); // expired session: the page will ask to log in again
    const detail = typeof body.detail === "string" ? body.detail
      : Array.isArray(body.detail) ? "Please check the form: " + body.detail.map((d: { msg: string }) => d.msg).join("; ")
      : `Request failed (${res.status})`;
    throw new ApiError(res.status, detail);
  }
  return res.json();
}

export const post = <T,>(path: string, body: unknown) => api<T>(path, { method: "POST", body: JSON.stringify(body) });
export const patch = <T,>(path: string, body: unknown) => api<T>(path, { method: "PATCH", body: JSON.stringify(body) });

const ID_KEY = "skillmind.learnerId";
const TOKEN_KEY = "skillmind.token";
const ls = () => (typeof window === "undefined" ? null : localStorage);
export const session = {
  id: () => ls()?.getItem(ID_KEY) ?? null,
  token: () => ls()?.getItem(TOKEN_KEY) ?? null,
  save: (s: Session) => { ls()?.setItem(ID_KEY, s.learner.id); ls()?.setItem(TOKEN_KEY, s.token); },
  clear: () => { ls()?.removeItem(ID_KEY); ls()?.removeItem(TOKEN_KEY); },
};
// Back-compat name used by pages: the logged-in learner's id.
export const learnerId = { get: () => (session.token() ? session.id() : null), clear: session.clear };

let coursePromise: Promise<Course> | null = null;
export const getCourse = () => (coursePromise ??= api<Course>("/api/course").catch((e) => {
  coursePromise = null; // allow retry after a failed load
  throw e;
}));

export const allConcepts = (c: Course) => c.modules.flatMap((m) => m.concepts);
