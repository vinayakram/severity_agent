from typing import Any, Dict, List


def should_create_ticket(result: Dict[str, Any]) -> bool:
    """
    Simple demo policy:
    create ticket only for SEV1.
    """
    return result.get("highest_severity") == "SEV1"


def build_ticket_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    incidents: List[Dict[str, Any]] = result.get("incidents", [])
    highest = result.get("highest_severity", "UNKNOWN")

    title = f"[{highest}] AI Ops Incident Detected"

    lines = [
        "### Incident Summary",
        "",
        f"- Highest Severity: {highest}",
        f"- Incident Count: {len(incidents)}",
        "",
        "### Triggered Rules",
    ]

    for incident in incidents:
        lines.append(
            f"- Rule {incident['rule_id']} | "
            f"{incident['category']} | "
            f"{incident['target']} | "
            f"{incident['severity']}"
        )

    if result.get("llm_summary"):
        lines.extend([
            "",
            "### LLM Summary",
            result["llm_summary"],
        ])

    return {
        "title": title,
        "body": "\n".join(lines),
        "labels": [highest.lower(), "ai-ops", "severity-agent"],
    }