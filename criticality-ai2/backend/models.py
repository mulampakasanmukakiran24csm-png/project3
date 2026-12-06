"""Pydantic schemas for structured Gemini output and validation."""

from typing import Literal

from pydantic import BaseModel, Field

CriticalityLevel = Literal["low", "medium", "high"]
Recommendation = Literal[
    "automate",
    "automate_with_oversight",
    "assist_only",
    "do_not_automate",
]


class RiskDimension(BaseModel):
    """A single scored risk dimension (e.g. security, fairness, safety)."""

    name: str = Field(description="Short name of the risk dimension.")
    score: int = Field(ge=1, le=10, description="Risk from 1 (minimal) to 10 (severe).")
    explanation: str = Field(description="One or two sentences justifying the score.")


class Assessment(BaseModel):
    """Risk assessment for automating one workflow with AI."""

    criticality_level: CriticalityLevel
    feasible: bool = Field(description="Whether AI automation is technically feasible.")
    feasibility_summary: str
    risk_score: int = Field(ge=1, le=10, description="Overall risk, 1 (low) to 10 (high).")
    risk_dimensions: list[RiskDimension] = Field(min_length=3, max_length=6)
    recommendation: Recommendation
    advantages: list[str] = Field(min_length=5, max_length=5, description="Exactly 5 pros.")
    disadvantages: list[str] = Field(min_length=5, max_length=5, description="Exactly 5 cons.")
    risks: list[str] = Field(min_length=3, max_length=8)
    mitigations: list[str] = Field(min_length=3, max_length=8)
    human_oversight: list[str] = Field(min_length=2, max_length=6)
    deployment_phases: list[str] = Field(min_length=3, max_length=5)


class AspectComparison(BaseModel):
    """One aspect compared between conventional AI and quantum computing."""

    aspect: str
    conventional_ai: str
    quantum_computing: str


class LevelComparison(BaseModel):
    """Conventional AI vs quantum computing for one criticality level."""

    level: CriticalityLevel
    quantum_practical_today: bool = Field(
        description="Whether quantum computing is practical for this level today."
    )
    summary: str
    comparisons: list[AspectComparison] = Field(min_length=5, max_length=5)


class QuantumAssessment(BaseModel):
    """Quantum vs conventional AI comparison across all criticality levels."""

    levels: list[LevelComparison] = Field(min_length=3, max_length=3)
    overall_conclusion: str
    caveats: list[str] = Field(min_length=2, max_length=5)
