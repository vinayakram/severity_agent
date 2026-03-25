import os
import json
from pathlib import Path

from agents.severity_agent import SeverityAgent
from adapters.llm.stub_llm import StubLLMClient
from adapters.ticket.github_adapter import GitHubTicketAdapter
from services.ticket_policy import should_create_ticket, build_ticket_payload


def get_sample_metrics() -> dict:
    """
    Sample normalized metrics payload.
    This intentionally triggers multiple rules including SEV1.
    """
    return {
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


def print_result(result_dict: dict) -> None:
    print("\n" + "=" * 80)
    print("SEVERITY EVALUATION RESULT")
    print("=" * 80)
    print(f"Highest Severity : {result_dict.get('highest_severity')}")
    print(f"Incident Count   : {len(result_dict.get('incidents', []))}")
    print()

    incidents = result_dict.get("incidents", [])
    if incidents:
        print("Triggered Incidents:")
        for idx, incident in enumerate(incidents, start=1):
            print(
                f"{idx}. Rule {incident['rule_id']} | "
                f"{incident['severity']} | "
                f"{incident['category']} | "
                f"{incident['target']}"
            )
            print(f"   Description : {incident['description']}")
            print(f"   Threshold   : {incident['threshold']}")
            print(f"   Actual      : {incident['actual_value']}")
    else:
        print("No incidents triggered.")

    print()
    print("LLM Summary:")
    print(result_dict.get("llm_summary"))
    print("=" * 80 + "\n")


def save_result(result_dict: dict, output_path: str = "output/result.json") -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result_dict, indent=2), encoding="utf-8")
    print(f"Saved result to: {path}")


def try_create_ticket(result_dict: dict) -> None:
    """
    Creates a GitHub issue only if policy says so and required env vars are present.

    Required environment variables:
      GITHUB_TOKEN=your_token
      GITHUB_REPO=your-username/your-repo
    """
    if not should_create_ticket(result_dict):
        print("No ticket created: policy did not match.")
        return

    github_token = os.getenv("GITHUB_TOKEN")
    github_repo = os.getenv("GITHUB_REPO")

    if not github_token or not github_repo:
        print("Ticket creation skipped: GITHUB_TOKEN or GITHUB_REPO not set.")
        print("Set them in CMD like this:")
        print("  set GITHUB_TOKEN=your_token_here")
        print("  set GITHUB_REPO=your-username/your-repo")
        return

    ticket_payload = build_ticket_payload(result_dict)
    adapter = GitHubTicketAdapter(token=github_token, repo=github_repo)

    try:
        response = adapter.create_ticket(ticket_payload)
        print("Ticket created successfully.")
        print(f"Issue URL: {response.get('html_url')}")
    except Exception as exc:
        print(f"Ticket creation failed: {exc}")


def main() -> None:
    rules_path = "configs/severity_rules.yaml"

    agent = SeverityAgent.from_config(
        rules_path=rules_path,
        llm_client=StubLLMClient(),
    )

    metrics = get_sample_metrics()
    result = agent.evaluate(metrics, with_llm_summary=True)
    result_dict = result.model_dump()

    print_result(result_dict)
    save_result(result_dict)
    try_create_ticket(result_dict)


if __name__ == "__main__":
    main()