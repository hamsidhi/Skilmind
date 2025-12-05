# backend/tests/test_agent2_curriculum.py

from backend.agents.agent2_generator import agent2, Agent2Generator


def print_curriculum_summary(persona: str) -> None:
    print("\n" + "=" * 80)
    print(f"Testing persona: {persona}")
    print("=" * 80)

    curriculum = agent2.generate_curriculum(persona)

    print("Course name:", curriculum.get("course_name"))
    print("Language:", curriculum.get("language"))
    print("Persona:", curriculum.get("persona"))

    modules = curriculum.get("modules", []) or []
    print("Total modules in curriculum:", len(modules))

    if modules:
        print("First 3 module_numbers and titles:")
        for m in modules[:3]:
            print(f"  - {m.get('module_number')}: {m.get('title')}")

    total_hours = curriculum.get("total_hours")
    print("Total hours:", total_hours)
    print("Duration weeks:", curriculum.get("duration_weeks"))
    print("Hours per week:", curriculum.get("hours_per_week"))

    print("Teaching methodology:", curriculum.get("teaching_methodology"))


def main() -> None:
    personas = [
        "Ambitious Placement Seeker",
        "Time-Constrained Professional",
        "Credibility-Building Graduate",
        "Self-Directed Freelancer",
        "Career Transformation Seeker",
        "Continuous Learning Enthusiast",
        # also test a random/unknown persona:
        "Some Random Persona",
    ]

    for p in personas:
        print_curriculum_summary(p)


if __name__ == "__main__":
    main()
