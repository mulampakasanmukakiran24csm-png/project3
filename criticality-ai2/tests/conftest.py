"""Shared fixtures: valid model outputs and a fake chain (no network calls)."""

import pytest

from backend.models import Assessment, QuantumAssessment


def make_assessment(level="medium") -> Assessment:
    return Assessment(
        criticality_level=level,
        feasible=True,
        feasibility_summary="Feasible with oversight.",
        risk_score=5,
        risk_dimensions=[
            {"name": "Financial", "score": 5, "explanation": "Some loss possible."},
            {"name": "Fraud", "score": 6, "explanation": "Abuse possible."},
            {"name": "Privacy", "score": 4, "explanation": "Customer data used."},
        ],
        recommendation="automate_with_oversight",
        advantages=[f"pro {i}" for i in range(5)],
        disadvantages=[f"con {i}" for i in range(5)],
        risks=["r1", "r2", "r3"],
        mitigations=["m1", "m2", "m3"],
        human_oversight=["o1", "o2"],
        deployment_phases=["p1", "p2", "p3"],
    )


def make_quantum() -> QuantumAssessment:
    def level(name):
        return {
            "level": name,
            "quantum_practical_today": False,
            "summary": "Mostly experimental.",
            "comparisons": [
                {"aspect": f"a{i}", "conventional_ai": "mature", "quantum_computing": "early"}
                for i in range(5)
            ],
        }

    return QuantumAssessment(
        levels=[level("low"), level("medium"), level("high")],
        overall_conclusion="Conventional AI is practical today.",
        caveats=["Experimental", "Hardware limited"],
    )


class FakeChain:
    def __init__(self, result=None, error=None):
        self.result, self.error = result, error

    def invoke(self, _inputs):
        if self.error:
            raise self.error
        return self.result


@pytest.fixture
def fake_chain(monkeypatch):
    """Patch the analyzer's chain builder with a controllable fake."""
    from backend.services import risk_analyzer

    def install(result=None, error=None):
        monkeypatch.setattr(
            risk_analyzer, "_build_chain", lambda _task: FakeChain(result, error)
        )

    return install
