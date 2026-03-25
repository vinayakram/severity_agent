# Project Structure

```
├── agents/              # High-level agent orchestration
│   └── severity_agent.py    # SeverityAgent: validates input, runs rule engine, calls LLM
├── services/            # Core business logic (no I/O dependencies)
│   ├── rule_engine.py       # RuleEngine: evaluates rules against normalized metrics
│   ├── config_loader.py     # Loads and validates YAML config files
│   └── ticket_policy.py     # Decides when/how to create tickets
├── schemas/             # Pydantic data models
│   └── severity_models.py   # MetricSnapshot (input), SeverityEvaluationResult (output)
├── adapters/            # External integrations (pluggable)
│   ├── llm/
│   │   ├── base.py          # BaseLLMClient Protocol
│   │   └── stub_llm.py      # StubLLMClient for local/test use
│   └── ticket/
│       ├── github_adapter.py    # GitHubTicketAdapter (creates GitHub Issues)
│       └── ticket_policy.py     # (legacy location — canonical is services/ticket_policy.py)
├── configs/
│   └── severity_rules.yaml  # All severity rules (source of truth for thresholds)
├── tests/
│   └── test_severity_agent.py   # unittest-based integration tests
├── output/              # Runtime output (e.g., result.json from run_demo.py)
├── run_demo.py          # End-to-end demo runner
└── requirements.txt
```

## Architecture Notes

- Data flows: raw metrics dict → `MetricSnapshot` (Pydantic validation) → `RuleEngine.evaluate()` → `SeverityEvaluationResult`
- `SeverityAgent` is the only public entry point; instantiate via `SeverityAgent.from_config()`
- Rules are loaded once at construction time; `RuleEngine` filters out `enabled: false` rules on init
- Incidents are sorted by severity (SEV1 first), then by `rule_id`
- New LLM providers: implement the `BaseLLMClient` Protocol in `adapters/llm/`
- New ticket providers: follow the pattern in `adapters/ticket/github_adapter.py`
- New metric conditions: add a branch in `RuleEngine._matches()` and a corresponding YAML `condition` key
