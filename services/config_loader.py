from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import yaml


class ConfigLoaderError(RuntimeError):
    pass


def load_yaml(path: str | Path) -> Dict[str, Any]:
    file_path = Path(path)
    if not file_path.exists():
        raise ConfigLoaderError(f"Config file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}

    if not isinstance(data, dict):
        raise ConfigLoaderError(f"Invalid YAML root structure in: {file_path}")

    return data


def load_rules_config(path: str | Path) -> List[Dict[str, Any]]:
    data = load_yaml(path)
    rules = data.get("rules")
    if not isinstance(rules, list):
        raise ConfigLoaderError("Expected 'rules' list in severity rules config")
    return rules
