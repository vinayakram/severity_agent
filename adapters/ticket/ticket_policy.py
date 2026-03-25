def should_create_ticket(result: dict) -> bool:
    return result.get("highest_severity") == "SEV1"


def build_ticket_payload(result: dict) -> dict:
    incidents = result.get("incidents", [])

    title = f"[{result['highest_severity']}] AI Ops Incident Detected"

    body_lines = ["### Incident Summary\n"]

    for inc in incidents:
        body_lines.append(
            f"- Rule {inc['rule_id']} | {inc['target']} | {inc['severity']}"
        )

    return {
        "title": title,
        "body": "\n".join(body_lines),
        "labels": [result["highest_severity"], "ai-ops"]
    }