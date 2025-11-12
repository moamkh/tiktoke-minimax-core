from __future__ import annotations

from typing import Optional, Tuple

from .board import Move, TicTacToeBoard
from .heuristics.base import HeuristicCallable
from .heuristics.utils import call_heuristic


def minimax(
    board: TicTacToeBoard,
    depth: int,
    alpha: float,
    beta: float,
    is_maximizing: bool,
    player_symbol: str,
    opponent_symbol: str,
    evaluator: HeuristicCallable,
) -> Tuple[float, Optional[Move]]:
    if depth == 0 or board.game_over():
        return call_heuristic(evaluator, board, player_symbol, opponent_symbol), None

    if is_maximizing:
        best_score = float("-inf")
        best_move: Optional[Move] = None
        for move in board.available_moves():
            row, col = move
            child = board.clone()
            child.make_move(row, col, player_symbol)

            score, _ = minimax(
                child,
                depth - 1,
                alpha,
                beta,
                False,
                player_symbol,
                opponent_symbol,
                evaluator,
            )

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, best_score)
            if beta <= alpha:
                break
        return best_score, best_move

    best_score = float("inf")
    best_move = None
    for move in board.available_moves():
        row, col = move
        child = board.clone()
        child.make_move(row, col, opponent_symbol)

        score, _ = minimax(
            child,
            depth - 1,
            alpha,
            beta,
            True,
            player_symbol,
            opponent_symbol,
            evaluator,
        )

        if score < best_score:
            best_score = score
            best_move = move

        beta = min(beta, best_score)
        if beta <= alpha:
            break
    return best_score, best_move

