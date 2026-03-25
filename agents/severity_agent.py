from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

from adapters.llm.base import BaseLLMClient
from adapters.llm.stub_llm import StubLLMClient
from schemas.severity_models import MetricSnapshot, SeverityEvaluationResult
from services.config_loader import load_rules_config
from services.rule_engine import RuleEngine


DEFAULT_RULES_PATH = Path(__file__).resolve().parent.parent / "configs" / "severity_rules.yaml"


class SeverityAgent:
    def __init__(self, rule_engine: RuleEngine, llm_client: Optional[BaseLLMClient] = None) -> None:
        self.rule_engine = rule_engine
        self.llm_client = llm_client

    @classmethod
    def from_config(cls, rules_path: str | Path = DEFAULT_RULES_PATH, llm_client: Optional[BaseLLMClient] = None) -> "SeverityAgent":
        rules = load_rules_config(rules_path)
        rule_engine = RuleEngine(rules)
        return cls(rule_engine=rule_engine, llm_client=llm_client)

    def evaluate(self, raw_metrics: Dict[str, Any], with_llm_summary: bool = False) -> SeverityEvaluationResult:
        validated_metrics = MetricSnapshot.model_validate(raw_metrics)
        normalized_metrics = validated_metrics.model_dump()

        incidents = self.rule_engine.evaluate(normalized_metrics)
        highest_severity = incidents[0]["severity"] if incidents else None

        llm_summary = None
        if with_llm_summary and self.llm_client:
            llm_summary = self.llm_client.explain(
                {
                    "highest_severity": highest_severity,
                    "incidents": incidents,
                }
            )

        return SeverityEvaluationResult(
            highest_severity=highest_severity,
            incidents=incidents,
            llm_summary=llm_summary,
        )


ALL_RULES_SAMPLE_INPUT: Dict[str, Any] = {
    "web_app_consecutive_failures": 3,
    "api_endpoint_consecutive_failures": 3,
    "db_connection_consecutive_failures": 3,
    "external_system_consecutive_failures": 3,
    "genai_api_connectivity_consecutive_failures": 3,
    "response_time_without_llm_ms": 2400,
    "response_time_without_llm_target_ms": 1000,
    "response_time_without_llm_target_breach_minutes": 10,
    "response_time_with_llm_ms": 4200,
    "response_time_with_llm_target_ms": 2000,
    "response_time_with_llm_target_breach_minutes": 10,
    "http_5xx_error_rate_percent": 5.2,
    "http_5xx_error_rate_breach_minutes": 5,
    "exception_count_current_week": 240,
    "exception_count_previous_week": 100,
    "concurrent_connections": 1200,
    "design_capacity_connections": 1000,
    "cpu_utilization_percent": 97,
    "cpu_80_breach_minutes": 20,
    "cpu_95_breach_minutes": 10,
    "memory_utilization_percent": 85,
    "memory_80_breach_minutes": 15,
    "memory_pressure_detected": True,
    "storage_utilization_percent": 91,
    "db_connections_in_use": 88,
    "db_connection_max_capacity": 100,
    "db_connection_exhaustion_detected": True,
    "batch_abnormal_termination_detected": True,
    "batch_time_limit_exceeded": True,
    "execution_time_seconds": 130,
    "expected_execution_time_seconds": 100,
    "ingestion_count_current_day": 650,
    "ingestion_count_previous_day": 1000,
    "external_integration_timeout_rate_percent": 10.5,
    "external_integration_consecutive_failures": 10,
    "external_integration_response_time_ms": 6000,
    "external_integration_normal_response_time_ms": 2500,
    "external_integration_response_time_breach_minutes": 10,
    "genai_call_failure_rate_percent": 10.2,
    "genai_timeout_rate_percent": 10.1,
    "genai_average_token_count_current_week": 18000,
    "genai_average_token_count_previous_week": 10000,
}


def demo() -> None:
    agent = SeverityAgent.from_config(llm_client=StubLLMClient())
    result = agent.evaluate(ALL_RULES_SAMPLE_INPUT, with_llm_summary=True)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    demo()
