"""Manual smoke test that calls the real Gemini API (requires GOOGLE_API_KEY).

Run:  python test_gemini.py
Offline unit tests live in tests/ and run with:  pytest
"""

import json

from backend.services.risk_analyzer import analyze_scenario

SCENARIOS = {
    "ecommerce": (
        "Automate refund approvals for online purchases "
        "up to a limited dollar amount."
    ),
    "medical": (
        "Use AI to assist doctors in reviewing medical images "
        "and flagging possible abnormalities."
    ),
    "quantum": (
        "Compare AI and quantum computing for automating "
        "routine office tasks, financial decisions, and medical decisions."
    ),
}


def main() -> None:
    for task, scenario in SCENARIOS.items():
        print("\n" + "=" * 60)
        print(f"TESTING TASK: {task.upper()}")
        print("=" * 60)

        try:
            response = analyze_scenario(task, scenario)
            print(json.dumps(response, indent=2))
        except ValueError as exc:
            print("Validation error:", exc)
        except RuntimeError as exc:
            print("Analysis error:", exc)


if __name__ == "__main__":
    main()
