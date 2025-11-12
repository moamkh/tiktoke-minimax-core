from __future__ import annotations

import inspect
import types
import uuid
from typing import Callable, Dict

from .base import HeuristicCallable, HeuristicLoadError, HeuristicSpec


class PythonHeuristicLoader:
    """Loads python heuristic functions from raw code strings."""

    @classmethod
    def load(cls, spec: HeuristicSpec) -> HeuristicCallable:
        module_name = f"heuristic_{uuid.uuid4().hex}"
        module = types.ModuleType(module_name)

        # Allow heuristics to import what they need. Sandboxing should be handled at a higher level.
        module.__dict__["__builtins__"] = __builtins__

        try:
            exec(spec.code, module.__dict__)  # noqa: S102 - trusted context
        except Exception as exc:  # pragma: no cover - surfaced to API response
            raise HeuristicLoadError(f"Failed to execute heuristic code: {exc}") from exc

        try:
            func = module.__dict__[spec.function_name]
        except KeyError as exc:
            raise HeuristicLoadError(
                f"Heuristic function '{spec.function_name}' is missing in uploaded code."
            ) from exc

        if not callable(func):
            raise HeuristicLoadError(
                f"Heuristic '{spec.function_name}' must be callable (found type {type(func)!r})."
            )

        cls._validate_signature(func)
        return func

    @staticmethod
    def _validate_signature(func: Callable[..., float]) -> None:
        signature = inspect.signature(func)
        params = list(signature.parameters.values())
        if not params:
            raise HeuristicLoadError(
                "Heuristic function must accept at least one argument for the board state."
            )
