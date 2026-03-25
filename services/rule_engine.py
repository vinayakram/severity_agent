from __future__ import annotations

from typing import Any, Dict, List


SEVERITY_ORDER = {"SEV1": 3, "SEV2": 2, "SEV3": 1}


class RuleEngine:
    def __init__(self, rules: List[Dict[str, Any]]) -> None:
        self.rules = [rule for rule in rules if rule.get("enabled", True)]

    def evaluate(self, metrics: Dict[str, Any]) -> List[Dict[str, Any]]:
        incidents: List[Dict[str, Any]] = []

        for rule in self.rules:
            if self._matches(rule, metrics):
                incidents.append(
                    {
                        "rule_id": rule["rule_id"],
                        "category": rule["category"],
                        "target": rule["target"],
                        "severity": rule["severity"],
                        "description": rule["description"],
                        "threshold": rule["threshold"],
                        "actual_value": self._build_actual_value(rule, metrics),
                    }
                )

        incidents.sort(key=lambda item: (-SEVERITY_ORDER[item["severity"]], item["rule_id"]))
        return incidents

    def _matches(self, rule: Dict[str, Any], metrics: Dict[str, Any]) -> bool:
        condition = rule["condition"]

        if condition == "gte":
            return metrics.get(rule["metric"], 0) >= rule["value"]

        if condition == "bool_true":
            return bool(metrics.get(rule["metric"], False)) is True

        if condition == "gt_for_duration":
            actual = metrics.get(rule["metric"], 0)
            baseline = metrics.get(rule["baseline_metric"], 0)
            duration = metrics.get(rule["duration_metric"], 0)
            return actual > baseline and duration >= rule["duration_value"]

        if condition == "gte_for_duration":
            actual = metrics.get(rule["metric"], 0)
            duration = metrics.get(rule["duration_metric"], 0)
            return actual >= rule["value"] and duration >= rule["duration_value"]

        if condition == "gte_multiplier_for_duration":
            actual = metrics.get(rule["metric"], 0)
            baseline = metrics.get(rule["baseline_metric"], 0)
            duration = metrics.get(rule["duration_metric"], 0)
            return baseline > 0 and actual >= (rule["value"] * baseline) and duration >= rule["duration_value"]

        if condition == "change_multiplier_gte":
            current = metrics.get(rule["metric"], 0)
            previous = metrics.get(rule["comparison_metric"], 0)
            return previous > 0 and current >= (rule["value"] * previous)

        if condition == "change_percent_abs_gte":
            current = metrics.get(rule["metric"], 0)
            previous = metrics.get(rule["comparison_metric"], 0)
            if previous <= 0:
                return False
            delta = abs(current - previous) / previous
            return delta >= rule["value"]

        if condition == "percent_capacity_gte":
            current = metrics.get(rule["metric"], 0)
            capacity = metrics.get(rule["baseline_metric"], 0)
            return capacity > 0 and (current / capacity) >= rule["value"]

        if condition == "capacity_exceeded":
            current = metrics.get(rule["metric"], 0)
            capacity = metrics.get(rule["baseline_metric"], 0)
            return capacity > 0 and current > capacity

        raise ValueError(f"Unsupported condition: {condition}")

    def _build_actual_value(self, rule: Dict[str, Any], metrics: Dict[str, Any]) -> Dict[str, Any]:
        fields = [
            rule.get("metric"),
            rule.get("baseline_metric"),
            rule.get("duration_metric"),
            rule.get("comparison_metric"),
        ]
        return {field: metrics.get(field) for field in fields if field}
