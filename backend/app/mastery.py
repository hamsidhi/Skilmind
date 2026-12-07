"""Per-concept mastery in 0..1. Moves up on correct work, down on mistakes; MASTERED unlocks the next concept."""

MASTERED = 0.8


def update(m: float, kind: str, correct: bool) -> float:
    if kind == "exercise":
        m = m + 0.5 * (1 - m) if correct else m * 0.9
    else:  # quiz question
        m = m + 0.4 * (1 - m) if correct else m * 0.75
    return round(max(0.0, min(1.0, m)), 3)
