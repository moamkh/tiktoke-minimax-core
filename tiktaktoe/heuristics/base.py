from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional

HeuristicCallable = Callable[..., float]


class HeuristicLoadError(RuntimeError):
    """Raised when a heuristic cannot be created from the provided spec."""


@dataclass
class HeuristicSpec:
    language: str
    code: str
    function_name: str = "evaluate"
    name: Optional[str] = None

