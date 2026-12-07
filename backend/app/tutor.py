"""Tutor: turns one fixed concept into a lesson in the learner's style.
Uses Claude when ANTHROPIC_API_KEY (or an `ant auth login` profile) is available; otherwise builds the lesson
from the hand-written content, so the app always works offline."""
import logging
import os

from .profile import MOTIVATIONS

log = logging.getLogger("skillmind.tutor")
MODEL = os.getenv("SKILLMIND_MODEL", "claude-opus-5-5")

SYSTEM = """You are SkillMind's Python tutor for Indian beginners. You re-teach ONE concept in the style requested.
Rules:
- Teach only the facts given for the concept. Do not introduce other Python features the learner hasn't seen (no loops, lists, if-statements, functions beyond what the facts mention).
- Every code example must be correct, runnable Python 3 and use only features from the facts.
- Never solve or reveal the exercise; the learner will do it next.
- Use short paragraphs, Markdown headings (##), and fenced ```python code blocks. No HTML.
- Use relatable everyday Indian examples (shops, cricket, exams, trains, UPI) when helpful.
- Keep the tone warm, direct and encouraging. No filler, no emojis."""

STYLE_TEXT = {
    "practice_first": "Start with the real-world problem and a code example; explain the idea AFTER the code.",
    "theory_first": "Start with the idea and how it works; show code AFTER the explanation.",
    "concise": "Be brief: key points only, one example.",
    "step_by_step": "Go slowly, step by step, and trace what Python does line by line in the example.",
    "analogy": "Explain using an everyday analogy before any technical terms.",
    "formal": "Use precise technical language and the exact rules; skip analogies.",
    "short": "Total length: under 220 words (a 5-minute micro-lesson).",
    "full": "Total length: 300-500 words.",
}


def _client():
    try:
        import anthropic
    except ImportError:
        return None
    if not (os.getenv("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_AUTH_TOKEN") or os.getenv("SKILLMIND_USE_PROFILE")):
        return None  # no credentials configured: use offline lessons
    try:
        return anthropic.Anthropic()
    except Exception as e:  # bad/missing credentials must never break the lesson page
        log.warning("Anthropic client unavailable: %s", e)
        return None


def ai_available() -> bool:
    return _client() is not None


def generate_ai_lesson(concept: dict, style: dict, motivation: str) -> str | None:
    client = _client()
    if client is None:
        return None
    instructions = "\n".join(f"- {STYLE_TEXT[v]}" for v in style.values())
    facts = "\n".join(f"- {f}" for f in concept["facts"])
    prompt = f"""Concept: {concept['title']}
Learning objectives: {'; '.join(concept['objectives'])}
Facts to teach (and nothing beyond them):
{facts}
Common pitfall to warn about: {concept['pitfall']}
Learner's goal: {MOTIVATIONS.get(motivation, motivation)} (pick examples that fit this goal)

Teaching style for this learner:
{instructions}

End with a "## Remember" section of 2-3 bullet points. Write the lesson now."""
    try:
        resp = client.beta.messages.create(
            model=MODEL,
            max_tokens=4000,
            system=SYSTEM,
            output_config={"effort": "low"},
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as e:  # network, auth, rate limit: fall back to the offline lesson
        log.warning("AI lesson failed, using offline lesson: %s", e)
        return None
    if resp.stop_reason not in ("end_turn", "max_tokens"):
        log.warning("AI lesson stop_reason=%s, using offline lesson", resp.stop_reason)
        return None
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    return text or None


def offline_lesson(concept: dict, style: dict) -> str:
    """Assembles the hand-written pieces in the order and depth the style asks for."""
    explain = concept["formal"] if style["explain"] == "formal" else concept["analogy"]
    facts = concept["facts"] if style["length"] == "full" or style["depth"] == "step_by_step" else concept["facts"][:3]
    idea = "## The idea\n\n" + explain + "\n\n" + "\n".join(f"- {f}" for f in facts)
    code = f"## See it in code\n\n```python\n{concept['example']}\n```\n\nOutput:\n\n```text\n{concept['example_output']}\n```"
    problem = "## The problem\n\n" + concept["hook"]
    pitfall = "## Watch out\n\n" + concept["pitfall"]
    parts = [problem, code, idea] if style["order"] == "practice_first" else [idea, code, problem]
    if style["depth"] != "concise" or style["length"] == "full":
        parts.append(pitfall)
    parts.append("## Remember\n\n" + "\n".join(f"- {o}" for o in concept["objectives"]))
    return "\n\n".join(parts)
