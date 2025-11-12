from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Tuple

from .board import Move, TicTacToeBoard
from .heuristics.base import HeuristicCallable
from .minimax import minimax


@dataclass
class MinimaxAgent:
    name: str
    symbol: str
    depth: int
    evaluator: HeuristicCallable

    @property
    def opponent_symbol(self) -> str:
        return "O" if self.symbol == "X" else "X"

    def choose_move(self, board: TicTacToeBoard) -> Tuple[Move, float]:
        score, move = minimax(
            board,
            self.depth,
            float("-inf"),
            float("inf"),
            True,
            self.symbol,
            self.opponent_symbol,
            self.evaluator,
        )
        if move is not None:
            return move, score

        # Depth might be zero; fall back to the first legal move.
        moves = board.available_moves()
        if not moves:
            raise ValueError("No legal moves available for current agent.")
        return moves[0], score
