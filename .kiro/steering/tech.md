# Tech Stack

- Language: Python 3.x
- Validation: Pydantic v2 (`pydantic>=2,<3`)
- Config parsing: PyYAML (`PyYAML>=6,<7`)
- HTTP (ticket adapter): `requests`
- Test framework: `unittest` (stdlib)

## Common Commands

```cmd
# Setup (Windows CMD)
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Run demo
python run_demo.py

# Run tests
python -m unittest tests.test_severity_agent
```

## Key Conventions

- Pydantic models use `model_validate()` for input and `model_dump()` for serialization
- `model_config = {"extra": "forbid"}` is set on `MetricSnapshot` — unknown fields raise validation errors
- Baseline/capacity fields must be > 0 (enforced by `@field_validator`)
- LLM clients implement the `BaseLLMClient` Protocol — duck typing, no inheritance required
- `StubLLMClient` is used for local dev and tests; never use a real LLM client in tests
- GitHub token and repo are read from environment variables (`GITHUB_TOKEN`, `GITHUB_REPO`)
