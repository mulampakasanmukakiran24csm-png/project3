
# Criticality AI

**AI-powered decision support for responsible automation.**

Criticality AI helps evaluate whether an automation workflow is appropriate, what risks it may create, and what safeguards and human oversight it needs.

> AI-generated assessments are decision support only. Verify recommendations before acting. They are not a substitute for professional judgment, especially in medical or other high-impact settings.

## Features

- Assess automation scenarios for e-commerce and medical workflows.
- Compare conventional AI and quantum computing across low-, medium-, and high-criticality applications.
- Display risk scores, risk dimensions, recommendations, and feasibility.
- Generate advantages, disadvantages, mitigations, human oversight requirements, and phased deployment plans.
- Validate user input and handle assessment errors.

## Tech Stack

- Python and Flask
- LangChain and Google Gemini
- Pydantic for structured assessment output and validation
- HTML, CSS, and JavaScript

## Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd <your-project-folder>
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure your API key

Copy `.env.example` to `.env` and set your Google Gemini API key:

```text
GOOGLE_API_KEY=your-gemini-api-key-here
# optional: GEMINI_MODEL=gemini-2.5-flash
```

**Do not commit `.env` or expose your API key.** Keep `.env` in `.gitignore`.

### 5. Run the application

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5000/
```

## How to Use

1. Open the application in your browser.
2. Select an assessment type.
3. Enter a specific automation scenario.
4. Submit the assessment.
5. Review the risk score, recommendation, safeguards, and human oversight requirements.

For quantum comparisons, select the quantum-comparison assessment type and review the comparison for each criticality level.

## Validation and Error Handling

- The scenario field is required (20-1000 characters); the assessment type must be known.
- Invalid input raises `ValueError` and returns HTTP 400 before any model call.
- Model/provider failures raise `RuntimeError` with a generic message (details are logged server-side, never returned) and return HTTP 502.
- Model output is validated against Pydantic schemas (e.g. exactly 5 pros and 5 cons; 5 comparisons for each of low/medium/high).
- Assessment results should be reviewed for relevance and accuracy before use.

## Architecture

```text
app.py                         Flask app: routes, security headers, rate limit
backend/config.py              Environment-based configuration
backend/ratelimit.py           Thread-safe sliding-window rate limiter
.github/workflows/ci.yml       CI: ruff lint + pytest on every push
backend/models.py              Pydantic output schemas
backend/prompts.py             Prompt templates
backend/services/risk_analyzer.py   LangChain chain: ChatPromptTemplate | Gemini.with_structured_output
templates/, static/            Frontend (no inline scripts; XSS-safe rendering)
tests/                         Offline pytest suite (no API key needed)
```

## Security

- API key read from environment only; `.env` is git-ignored.
- Untrusted scenario text is delimited and the system prompt instructs the model to treat it as data (prompt-injection mitigation).
- Request size limit, per-IP rate limit, strict CSP and other security headers.
- Frontend uses `textContent` only, never `innerHTML`.
- Flask debug mode is off.

## Testing

Run the offline unit tests (no API key required):

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

`GET /health` returns `{"status": "ok"}` for uptime checks.

Run a live smoke test against Gemini (requires `GOOGLE_API_KEY`):

```bash
python test_gemini.py
```

Scenarios to try manually:
- A valid e-commerce scenario.
- A high-criticality medical scenario.
- A quantum-computing comparison scenario.
- Empty or too-short input to check validation.

Do not use real patient data in test scenarios.

## Responsible Use

Criticality AI provides AI-generated assessments, not guarantees of safety or correctness. High-impact decisions require appropriate human review, validation, monitoring, and safeguards. Quantum-computing capabilities should be distinguished from experimental research and future potential.
## Demo
![Criticality AI demo](screenshots/demo.png)
