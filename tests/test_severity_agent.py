import unittest

from agents.severity_agent import ALL_RULES_SAMPLE_INPUT, SeverityAgent
from adapters.llm.stub_llm import StubLLMClient


class TestSeverityAgent(unittest.TestCase):
    def setUp(self) -> None:
        self.agent = SeverityAgent.from_config(llm_client=StubLLMClient())

    def test_all_rules_sample_produces_incidents(self) -> None:
        result = self.agent.evaluate(ALL_RULES_SAMPLE_INPUT, with_llm_summary=True)

        self.assertEqual(result.highest_severity, "SEV1")
        self.assertTrue(len(result.incidents) >= 26)
        self.assertIsNotNone(result.llm_summary)

        triggered_rule_ids = {incident["rule_id"] for incident in result.incidents}
        for expected_rule_id in range(1, 27):
            self.assertIn(expected_rule_id, triggered_rule_ids)

    def test_no_incident_case(self) -> None:
        clean_input = {
            "web_app_consecutive_failures": 0,
            "api_endpoint_consecutive_failures": 0,
            "db_connection_consecutive_failures": 0,
            "external_system_consecutive_failures": 0,
            "genai_api_connectivity_consecutive_failures": 0,
            "response_time_without_llm_ms": 900,
            "response_time_without_llm_target_ms": 1000,
            "response_time_without_llm_target_breach_minutes": 0,
            "response_time_with_llm_ms": 1800,
            "response_time_with_llm_target_ms": 2000,
            "response_time_with_llm_target_breach_minutes": 0,
            "http_5xx_error_rate_percent": 0.5,
            "http_5xx_error_rate_breach_minutes": 0,
            "exception_count_current_week": 90,
            "exception_count_previous_week": 100,
            "concurrent_connections": 500,
            "design_capacity_connections": 1000,
            "cpu_utilization_percent": 50,
            "cpu_80_breach_minutes": 0,
            "cpu_95_breach_minutes": 0,
            "memory_utilization_percent": 55,
            "memory_80_breach_minutes": 0,
            "memory_pressure_detected": False,
            "storage_utilization_percent": 60,
            "db_connections_in_use": 40,
            "db_connection_max_capacity": 100,
            "db_connection_exhaustion_detected": False,
            "batch_abnormal_termination_detected": False,
            "batch_time_limit_exceeded": False,
            "execution_time_seconds": 105,
            "expected_execution_time_seconds": 100,
            "ingestion_count_current_day": 950,
            "ingestion_count_previous_day": 1000,
            "external_integration_timeout_rate_percent": 1,
            "external_integration_consecutive_failures": 0,
            "external_integration_response_time_ms": 2500,
            "external_integration_normal_response_time_ms": 2500,
            "external_integration_response_time_breach_minutes": 0,
            "genai_call_failure_rate_percent": 1,
            "genai_timeout_rate_percent": 1,
            "genai_average_token_count_current_week": 12000,
            "genai_average_token_count_previous_week": 10000,
        }

        result = self.agent.evaluate(clean_input, with_llm_summary=True)
        self.assertIsNone(result.highest_severity)
        self.assertEqual(len(result.incidents), 0)
        self.assertEqual(
            result.llm_summary,
            "No incidents detected. System is within configured thresholds.",
        )

    def test_validation_rejects_unknown_fields(self) -> None:
        payload = dict(ALL_RULES_SAMPLE_INPUT)
        payload["random_hacker_field"] = "DROP TABLE"

        with self.assertRaises(Exception):
            self.agent.evaluate(payload)

    def test_validation_rejects_invalid_baseline(self) -> None:
        payload = dict(ALL_RULES_SAMPLE_INPUT)
        payload["response_time_without_llm_target_ms"] = 0

        with self.assertRaises(Exception):
            self.agent.evaluate(payload)


if __name__ == "__main__":
    unittest.main()
