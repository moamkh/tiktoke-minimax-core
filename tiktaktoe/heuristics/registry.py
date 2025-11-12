from __future__ import annotations

from typing import Callable, Dict

from .base import HeuristicCallable, HeuristicLoadError, HeuristicSpec
from .python_loader import PythonHeuristicLoader


class HeuristicRegistry:
    """Registry that maps languages to loader callables."""

    _loaders: Dict[str, Callable[[HeuristicSpec], HeuristicCallable]] = {
        "python": PythonHeuristicLoader.load,
    }

    @classmethod
    def register(cls, language: str, loader: Callable[[HeuristicSpec], HeuristicCallable]) -> None:
        cls._loaders[language.lower()] = loader

    @classmethod
    def load(cls, spec: HeuristicSpec) -> HeuristicCallable:
        try:
            loader = cls._loaders[spec.language.lower()]
        except KeyError as exc:
            raise HeuristicLoadError(
                f"Language '{spec.language}' is not supported yet. "
                "Extend HeuristicRegistry to plug in additional runtimes."
            ) from exc

        return loader(spec)

