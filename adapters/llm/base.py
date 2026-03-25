from __future__ import annotations

from typing import Any, Dict, Protocol


class BaseLLMClient(Protocol):
    def explain(self, payload: Dict[str, Any]) -> str:
        ...
