from __future__ import annotations

import importlib.abc
import importlib.util
from pathlib import Path
from typing import Callable, Dict, List

SAMPLES_DIR = Path(__file__).resolve().parent / "heuristic_samples"


def _discover_files() -> List[Path]:
    files = []
    if SAMPLES_DIR.exists():
        for file in sorted(SAMPLES_DIR.glob("*.py")):
            if file.name == "__init__.py":
                continue
            files.append(file)
    return files


def list_heuristics() -> List[Dict[str, str]]:
    heuristics = []
    for file in _discover_files():
        heuristics.append(
            {
                "id": file.name,
                "label": file.stem.replace("_", " ").title(),
                "path": str(file),
            }
        )
    return heuristics


def load_heuristic(file_name: str) -> Callable:
    file_path = SAMPLES_DIR / file_name
    if not file_path.exists():
        raise FileNotFoundError(f"Heuristic file not found: {file_path}")

    module_name = f"heuristic_{file_path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot import heuristic from {file_path}")

    module = importlib.util.module_from_spec(spec)
    loader = spec.loader
    assert isinstance(loader, importlib.abc.Loader)
    loader.exec_module(module)  # type: ignore[arg-type]

    func = getattr(module, "evaluate", None)
    if not callable(func):
        raise AttributeError(f"No callable 'evaluate' found in {file_name}")
    return func
