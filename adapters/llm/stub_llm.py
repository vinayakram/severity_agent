from __future__ import annotations

from typing import Any, Dict


class StubLLMClient:
    def explain(self, payload: Dict[str, Any]) -> str:
        incidents = payload.get("incidents", [])
        highest = payload.get("highest_severity")
        if not incidents:
            return "No incidents detected. System is within configured thresholds."

        top = incidents[0]
        return (
            f"{len(incidents)} incidents detected. Highest severity is {highest}. "
            f"Top impacted area: {top['category']} / {top['target']}. "
            f"Use deterministic rules for severity and investigate the SEV1 items first."
        )
