"""Learner profile: a vector of teaching dimensions (0..1), built at onboarding and nudged by behaviour."""

DIMENSIONS = {
    "approach": ("Theory first", "Practice first"),
    "pace": ("Slow and deep", "Fast and concise"),
    "abstraction": ("Analogies and stories", "Formal definitions"),
    "session": ("Short micro-sessions", "Long focused sessions"),
}

MOTIVATIONS = {
    "placement": "Get placed / crack interviews",
    "career_switch": "Switch my career into tech",
    "upskill": "Grow in my current job",
    "freelance": "Build things and earn on my own",
    "credibility": "Build a portfolio and credentials",
    "curiosity": "Learn for fun and curiosity",
}

# Each option nudges dimensions. Questions are self-report; micro-tasks (below) are behavioural and weigh more.
QUESTIONS = [
    {"id": "q_new_gadget", "text": "You get a new gadget. What do you do first?", "options": [
        {"label": "Start pressing buttons and figure it out", "effects": {"approach": 0.25}},
        {"label": "Read the manual, then try it", "effects": {"approach": -0.25}},
        {"label": "Watch someone else use it once", "effects": {"approach": 0.05, "abstraction": -0.1}},
    ]},
    {"id": "q_stuck", "text": "When you're stuck on something new, what helps most?", "options": [
        {"label": "A real-life comparison or story", "effects": {"abstraction": -0.25}},
        {"label": "A precise definition and the rules", "effects": {"abstraction": 0.25}},
        {"label": "A worked example I can copy and change", "effects": {"approach": 0.15}},
    ]},
    {"id": "q_speed", "text": "Which sounds more like you?", "options": [
        {"label": "Give me the key points, I'll move fast", "effects": {"pace": 0.25}},
        {"label": "I like to go step by step until it really clicks", "effects": {"pace": -0.25}},
    ]},
    {"id": "q_time", "text": "How do you usually study?", "options": [
        {"label": "10–15 minutes whenever I get time", "effects": {"session": -0.3}},
        {"label": "Proper 45+ minute sessions", "effects": {"session": 0.3}},
        {"label": "It varies", "effects": {}},
    ]},
    {"id": "q_motivation", "text": "Why are you learning Python?", "options": [
        {"label": label, "motivation": key, "effects": {}} for key, label in MOTIVATIONS.items()
    ]},
]

# Micro-task 1: the learner picks one of two explanations of the same idea (behaviour, not self-report).
EXPLANATION_PICK = {
    "id": "mt_explain",
    "text": "Here's the same idea explained two ways. Which one made more sense to you?",
    "topic": "What is a variable?",
    "options": [
        {"label": "A variable is like a labelled jar. The label is the name, and you can put a different value in it whenever you want.", "effects": {"abstraction": -0.3}},
        {"label": "A variable is a name bound to a value in memory. Assignment (=) evaluates the right side and binds the result to the name.", "effects": {"abstraction": 0.3}},
    ],
}
# Micro-task 2: show a concept, learner chooses to see the code or the explanation first.
ORDER_PICK = {
    "id": "mt_order",
    "text": "You're about to learn something new. Which button do you press first?",
    "options": [
        {"label": "Show me the code", "effects": {"approach": 0.3}},
        {"label": "Explain the idea first", "effects": {"approach": -0.3}},
    ],
}
# Micro-task 3 (client-measured): a tiny coding task; time + attempts feed `pace`.


def clamp(x: float) -> float:
    return max(0.0, min(1.0, round(x, 3)))


def build_profile(answers: dict, coding_seconds: float | None = None, coding_attempts: int | None = None) -> dict:
    """answers: {question_id: option_index}. Unknown ids/indices are rejected by validate_answers()."""
    dims = {d: 0.5 for d in DIMENSIONS}
    motivation = "curiosity"
    for item in QUESTIONS + [EXPLANATION_PICK, ORDER_PICK]:
        idx = answers.get(item["id"])
        if idx is None:
            continue
        opt = item["options"][idx]
        motivation = opt.get("motivation", motivation)
        for d, v in opt["effects"].items():
            dims[d] += v
    if coding_seconds is not None:
        if coding_seconds < 45 and (coding_attempts or 1) <= 1:
            dims["pace"] += 0.15
        elif coding_seconds > 150 or (coding_attempts or 1) >= 3:
            dims["pace"] -= 0.15
    return {"dims": {d: clamp(v) for d, v in dims.items()}, "motivation": motivation}


def validate_answers(answers: dict) -> str | None:
    items = {i["id"]: i for i in QUESTIONS + [EXPLANATION_PICK, ORDER_PICK]}
    for qid, idx in answers.items():
        if qid not in items:
            return f"Unknown question: {qid}"
        if not isinstance(idx, int) or not 0 <= idx < len(items[qid]["options"]):
            return f"Invalid option for {qid}"
    missing = [q for q in items if q not in answers]
    return f"Missing answers: {', '.join(missing)}" if missing else None


# Behaviour -> small nudges. Kept small so one click never flips a learner's whole style.
EVENT_EFFECTS = {
    "explain_differently": {"pace": -0.03},          # abstraction flip handled in apply_event
    "jumped_to_practice": {"approach": 0.04},        # opened the exercise before finishing the lesson
    "quiz_wrong": {"pace": -0.02},
    "exercise_fast_pass": {"pace": 0.03},            # passed first try, quickly
    "exercise_struggle": {"pace": -0.04},            # 3+ failed attempts
}


def apply_event(dims: dict, event: str) -> dict:
    new = dict(dims)
    for d, v in EVENT_EFFECTS.get(event, {}).items():
        new[d] = clamp(new[d] + v)
    if event == "explain_differently":  # current style didn't land: drift towards the other abstraction style
        new["abstraction"] = clamp(new["abstraction"] + (0.05 if new["abstraction"] < 0.5 else -0.05))
    return new


def persona_label(dims: dict) -> dict:
    practical, fast = dims["approach"] >= 0.5, dims["pace"] >= 0.5
    label, blurb = {
        (True, True): ("The Builder", "You learn by doing, fast. You'll get a problem first and short, sharp explanations."),
        (True, False): ("The Tinkerer", "You learn by doing, carefully. You'll get hands-on problems with step-by-step support."),
        (False, True): ("The Sprinter", "You like the idea first, then move quickly. You'll get crisp concepts, then practice."),
        (False, False): ("The Thinker", "You like to understand deeply before doing. You'll get thorough explanations, then practice."),
    }[(practical, fast)]
    return {"label": label, "blurb": blurb}


def teaching_style(dims: dict, variant: int = 0) -> dict:
    """Discrete style used for lesson generation + caching. variant>0 = 'explain differently' (flip abstraction)."""
    formal = dims["abstraction"] >= 0.5
    if variant % 2 == 1:
        formal = not formal
    return {
        "order": "practice_first" if dims["approach"] >= 0.5 else "theory_first",
        "depth": "concise" if dims["pace"] >= 0.5 else "step_by_step",
        "explain": "formal" if formal else "analogy",
        "length": "short" if dims["session"] < 0.5 else "full",
    }


def style_key(style: dict) -> str:
    return "|".join(f"{k}={style[k]}" for k in sorted(style))
