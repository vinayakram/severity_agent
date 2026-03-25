from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, field_validator


class MetricSnapshot(BaseModel):
    web_app_consecutive_failures: int = 0
    api_endpoint_consecutive_failures: int = 0
    db_connection_consecutive_failures: int = 0
    external_system_consecutive_failures: int = 0
    genai_api_connectivity_consecutive_failures: int = 0

    response_time_without_llm_ms: float = 0.0
    response_time_without_llm_target_ms: float = 1.0
    response_time_without_llm_target_breach_minutes: int = 0

    response_time_with_llm_ms: float = 0.0
    response_time_with_llm_target_ms: float = 1.0
    response_time_with_llm_target_breach_minutes: int = 0

    http_5xx_error_rate_percent: float = 0.0
    http_5xx_error_rate_breach_minutes: int = 0

    exception_count_current_week: int = 0
    exception_count_previous_week: int = 0

    concurrent_connections: int = 0
    design_capacity_connections: int = 1

    cpu_utilization_percent: float = 0.0
    cpu_80_breach_minutes: int = 0
    cpu_95_breach_minutes: int = 0

    memory_utilization_percent: float = 0.0
    memory_80_breach_minutes: int = 0
    memory_pressure_detected: bool = False

    storage_utilization_percent: float = 0.0

    db_connections_in_use: int = 0
    db_connection_max_capacity: int = 1
    db_connection_exhaustion_detected: bool = False

    batch_abnormal_termination_detected: bool = False
    batch_time_limit_exceeded: bool = False

    execution_time_seconds: float = 0.0
    expected_execution_time_seconds: float = 1.0

    ingestion_count_current_day: int = 0
    ingestion_count_previous_day: int = 0

    external_integration_timeout_rate_percent: float = 0.0
    external_integration_consecutive_failures: int = 0
    external_integration_response_time_ms: float = 0.0
    external_integration_normal_response_time_ms: float = 1.0
    external_integration_response_time_breach_minutes: int = 0

    genai_call_failure_rate_percent: float = 0.0
    genai_timeout_rate_percent: float = 0.0
    genai_average_token_count_current_week: int = 0
    genai_average_token_count_previous_week: int = 0

    model_config = {"extra": "forbid"}

    @field_validator(
        "response_time_without_llm_target_ms",
        "response_time_with_llm_target_ms",
        "design_capacity_connections",
        "db_connection_max_capacity",
        "expected_execution_time_seconds",
        "external_integration_normal_response_time_ms",
    )
    @classmethod
    def positive_baselines(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("baseline / target / capacity values must be greater than 0")
        return value

    @field_validator(
        "web_app_consecutive_failures",
        "api_endpoint_consecutive_failures",
        "db_connection_consecutive_failures",
        "external_system_consecutive_failures",
        "genai_api_connectivity_consecutive_failures",
        "response_time_without_llm_target_breach_minutes",
        "response_time_with_llm_target_breach_minutes",
        "http_5xx_error_rate_breach_minutes",
        "exception_count_current_week",
        "exception_count_previous_week",
        "concurrent_connections",
        "cpu_80_breach_minutes",
        "cpu_95_breach_minutes",
        "memory_80_breach_minutes",
        "db_connections_in_use",
        "ingestion_count_current_day",
        "ingestion_count_previous_day",
        "external_integration_consecutive_failures",
        "external_integration_response_time_breach_minutes",
        "genai_average_token_count_current_week",
        "genai_average_token_count_previous_week",
    )
    @classmethod
    def non_negative_ints(cls, value: int) -> int:
        if value < 0:
            raise ValueError("value cannot be negative")
        return value

    @field_validator(
        "http_5xx_error_rate_percent",
        "cpu_utilization_percent",
        "memory_utilization_percent",
        "storage_utilization_percent",
        "external_integration_timeout_rate_percent",
        "genai_call_failure_rate_percent",
        "genai_timeout_rate_percent",
    )
    @classmethod
    def non_negative_percentages(cls, value: float) -> float:
        if value < 0:
            raise ValueError("percentage cannot be negative")
        return value


class SeverityEvaluationResult(BaseModel):
    highest_severity: Optional[str]
    incidents: List[Dict[str, Any]]
    llm_summary: Optional[str] = None
