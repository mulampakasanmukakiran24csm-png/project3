import pytest

from backend.services.risk_analyzer import analyze_scenario, validate_inputs
from tests.conftest import make_assessment, make_quantum

GOOD = "Automate refund approvals for online purchases up to a limited amount."


@pytest.mark.parametrize("scenario", ["", "   ", "too short", "x" * 1001])
def test_invalid_scenarios_rejected(scenario):
    with pytest.raises(ValueError):
        validate_inputs("ecommerce", scenario)


def test_unknown_task_rejected():
    with pytest.raises(ValueError):
        validate_inputs("banking", GOOD)


def test_non_string_scenario_rejected():
    with pytest.raises(ValueError):
        validate_inputs("ecommerce", None)


def test_whitespace_is_normalised():
    _, cleaned = validate_inputs("medical", "Review   medical\nimages   for abnormalities.")
    assert cleaned == "Review medical images for abnormalities."


def test_ecommerce_success(fake_chain):
    fake_chain(make_assessment("medium"))
    result = analyze_scenario("ecommerce", GOOD)
    assert result["criticality_level"] == "medium"
    assert len(result["advantages"]) == 5 and len(result["disadvantages"]) == 5


def test_medical_success_accepts_dict_result(fake_chain):
    fake_chain(make_assessment("high").model_dump())
    assert analyze_scenario("medical", GOOD)["criticality_level"] == "high"


def test_quantum_success(fake_chain):
    fake_chain(make_quantum())
    result = analyze_scenario("quantum", GOOD)
    assert [lvl["level"] for lvl in result["levels"]] == ["low", "medium", "high"]


def test_provider_failure_is_generic_runtime_error(fake_chain):
    fake_chain(error=Exception("secret-key-123 leaked in provider message"))
    with pytest.raises(RuntimeError) as exc:
        analyze_scenario("ecommerce", GOOD)
    assert "secret-key-123" not in str(exc.value)


def test_none_result_raises(fake_chain):
    fake_chain(None)
    with pytest.raises(RuntimeError):
        analyze_scenario("ecommerce", GOOD)


def test_control_and_zero_width_characters_removed():
    text = "Automate​ refund\x00 approvals‮ for online purchases."
    _, cleaned = validate_inputs("ecommerce", text)
    assert cleaned == "Automate refund approvals for online purchases."


def test_retries_once_on_invalid_output_then_succeeds(monkeypatch):
    from backend.services import risk_analyzer

    outputs = iter([{"bad": "shape"}, make_assessment()])

    class Flaky:
        calls = 0

        def invoke(self, _inputs):
            Flaky.calls += 1
            return next(outputs)

    monkeypatch.setattr(risk_analyzer, "_build_chain", lambda _task: Flaky())
    assert analyze_scenario("ecommerce", GOOD)["risk_score"] == 5
    assert Flaky.calls == 2


def test_missing_api_key_gives_clear_error(monkeypatch):
    from backend.services import risk_analyzer

    risk_analyzer._build_chain.cache_clear()
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.setattr("backend.config.load_dotenv", lambda *a, **k: None, raising=False)
    with pytest.raises(RuntimeError, match="GOOGLE_API_KEY"):
        analyze_scenario("ecommerce", GOOD)


def test_invalid_model_output_raises(fake_chain):
    fake_chain({"criticality_level": "medium"})
    with pytest.raises(RuntimeError):
        analyze_scenario("ecommerce", GOOD)
