"""Scenario analysis using LangChain and Google Gemini with structured output."""

import logging
import unicodedata
from functools import lru_cache

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, ValidationError

from backend import config
from backend.models import Assessment, QuantumAssessment
from backend.prompts import (
    ECOMMERCE_SYSTEM,
    HUMAN_TEMPLATE,
    MEDICAL_SYSTEM,
    QUANTUM_SYSTEM,
)

logger = logging.getLogger(__name__)

# task name -> (system prompt, output schema)
TASKS: dict[str, tuple[str, type[BaseModel]]] = {
    "ecommerce": (ECOMMERCE_SYSTEM, Assessment),
    "medical": (MEDICAL_SYSTEM, Assessment),
    "quantum": (QUANTUM_SYSTEM, QuantumAssessment),
}


def validate_inputs(task: str, scenario: str) -> tuple[str, str]:
    """Validate and normalise user input.

    Raises:
        ValueError: if the task is unknown or the scenario is empty/too short/too long.
    """
    if not isinstance(task, str) or task not in TASKS:
        raise ValueError(f"Unknown assessment type. Choose one of: {', '.join(TASKS)}.")
    if not isinstance(scenario, str):
        raise ValueError("Scenario must be text.")

    # Drop control/format characters (e.g. NUL, zero-width, bidi overrides), then
    # collapse whitespace so the prompt only ever sees plain visible text.
    printable = "".join(
        ch for ch in scenario if ch.isspace() or unicodedata.category(ch)[0] != "C"
    )
    cleaned = " ".join(printable.split())
    if not cleaned:
        raise ValueError("Scenario is required.")
    if len(cleaned) < config.MIN_SCENARIO_LENGTH:
        raise ValueError(
            f"Scenario is too short (minimum {config.MIN_SCENARIO_LENGTH} characters)."
        )
    if len(cleaned) > config.MAX_SCENARIO_LENGTH:
        raise ValueError(
            f"Scenario is too long (maximum {config.MAX_SCENARIO_LENGTH} characters)."
        )
    return task, cleaned


@lru_cache(maxsize=len(TASKS))
def _build_chain(task: str) -> Runnable:
    """Build (and cache) the prompt | structured-LLM chain for a task."""
    system_prompt, schema = TASKS[task]
    prompt = ChatPromptTemplate.from_messages(
        [("system", system_prompt), ("human", HUMAN_TEMPLATE)]
    )
    llm = ChatGoogleGenerativeAI(
        model=config.get_model_name(),
        google_api_key=config.get_api_key(),
        temperature=config.LLM_TEMPERATURE,
        timeout=config.LLM_TIMEOUT_SECONDS,
        max_retries=config.LLM_MAX_RETRIES,
    )
    return prompt | llm.with_structured_output(schema)


def analyze_scenario(task: str, scenario: str) -> dict:
    """Assess a scenario and return a validated, JSON-serialisable dict.

    Raises:
        ValueError: invalid input (safe to show to the user).
        RuntimeError: configuration or model failure (generic message; details logged).
    """
    task, scenario = validate_inputs(task, scenario)
    _, schema = TASKS[task]

    try:
        chain = _build_chain(task)
    except RuntimeError:
        raise  # configuration errors such as a missing API key are already clear
    except Exception as exc:  # noqa: BLE001
        logger.exception("Could not build the LLM chain for task %s", task)
        raise RuntimeError("The assessment service is misconfigured.") from exc

    for attempt in range(1, config.MAX_OUTPUT_ATTEMPTS + 1):
        try:
            result = chain.invoke({"scenario": scenario})
        except Exception as exc:  # noqa: BLE001 - provider errors vary widely
            logger.exception("Gemini call failed for task %s", task)
            raise RuntimeError("The assessment service failed. Please try again.") from exc

        try:
            return _validate_output(schema, result)
        except (ValidationError, ValueError) as exc:
            # LLM output is non-deterministic; one more try often fixes a bad shape.
            logger.warning(
                "Invalid model output for %s (attempt %d/%d): %s",
                task, attempt, config.MAX_OUTPUT_ATTEMPTS, type(exc).__name__,
            )

    raise RuntimeError("The model returned an invalid assessment. Please try again.")


def _validate_output(schema: type[BaseModel], result: object) -> dict:
    """Validate whatever the provider returned against the task schema."""
    if result is None:
        raise ValueError("empty model result")
    data = result.model_dump() if isinstance(result, BaseModel) else result
    return schema.model_validate(data).model_dump()
