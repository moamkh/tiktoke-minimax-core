from __future__ import annotations

import inspect
from typing import Callable, List

from ..board import TicTacToeBoard
from .base import HeuristicCallable


def call_heuristic(
    func: HeuristicCallable,
    board: TicTacToeBoard,
    symbol: str,
    opponent_symbol: str,
) -> float:
    """Invoke heuristics while being permissive about optional arguments."""

    board_state: List[List[str]] = board.snapshot()
    signature = inspect.signature(func)
    params = list(signature.parameters.keys())

    if len(params) == 1:
        return float(func(board_state))
    if len(params) == 2:
        return float(func(board_state, symbol))
    return float(func(board_state, symbol, opponent_symbol))

