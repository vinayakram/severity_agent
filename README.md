# AI Ops Agents - Severity Agent Package

Config-driven, infrastructure-independent Severity AI Agent with deterministic rule evaluation and optional LLM summarization.

## What is included
- Config-driven severity rules in YAML
- Infrastructure-independent rule engine
- Strict Pydantic validation for normalized metrics
- Pluggable LLM adapter interface
- Safe stub LLM for local execution
- Unit tests with sample payloads
- Demo runner

## Quick start (Windows CMD)

```cmd
cd ai-ops-agents-package
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python run_demo.py
python -m unittest tests.test_severity_agent
```

## Architect review summary
- Severity classification is deterministic and config-driven.
- Thresholds and rule behavior are externalized to YAML, reducing code changes for policy updates.
- The agent is infrastructure-independent because all source-specific telemetry must be normalized before rule evaluation.
- The LLM is not used to decide severity; it is used only for structured summary generation.
- This makes the solution testable, predictable, and safer against prompt injection.

## Next production step
Attach a metrics adapter that normalizes Azure Monitor, CloudWatch, Datadog, Prometheus, or file inputs into the internal metric schema used by the agent.
