export const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8010";

export type Dims = { approach: number; pace: number; abstraction: number; session: number };
export type Style = { order: string; depth: string; explain: string; length: string };
export type Learner = {
  id: string;
  name: string;
  dims: Dims;
  motivation: string;
  persona: { label: string; blurb: string };
  style: Style;
  mastery: Record<string, number>;
  next_concept: string | null;
  completed: boolean;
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
export type Lesson = { concept_id: string; title: string; markdown: string; style: Style; source: "ai" | "offline"; variant: number };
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
      headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    });
  } catch {
    throw new ApiError(0, "Can't reach the SkillMind server. Is the backend running on " + API + "?");
  }
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    const detail = typeof body.detail === "string" ? body.detail : `Request failed (${res.status})`;
    throw new ApiError(res.status, detail);
  }
  return res.json();
}

export const post = <T,>(path: string, body: unknown) => api<T>(path, { method: "POST", body: JSON.stringify(body) });

const KEY = "skillmind.learnerId";
export const learnerId = {
  get: () => (typeof window === "undefined" ? null : localStorage.getItem(KEY)),
  set: (id: string) => localStorage.setItem(KEY, id),
  clear: () => localStorage.removeItem(KEY),
};

let coursePromise: Promise<Course> | null = null;
export const getCourse = () => (coursePromise ??= api<Course>("/api/course").catch((e) => {
  coursePromise = null; // allow retry after a failed load
  throw e;
}));

export const allConcepts = (c: Course) => c.modules.flatMap((m) => m.concepts);
