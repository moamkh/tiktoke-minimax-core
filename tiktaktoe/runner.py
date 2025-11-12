from __future__ import annotations

from dataclasses import dataclass
from time import perf_counter
from typing import Dict, List, Optional

from .agents import MinimaxAgent
from .board import TicTacToeBoard
from .heuristics.base import HeuristicCallable


@dataclass
class PlayerDefinition:
    name: str
    symbol: str
    evaluator: HeuristicCallable
    depth: int = 3


@dataclass
class StepRecord:
    turn: int
    player: str
    symbol: str
    move: Dict[str, int]
    board_after_move: List[List[str]]
    score: float
    duration_ms: float


@dataclass
class GameResult:
    steps: List[StepRecord]
    winner: Optional[str]
    winner_symbol: Optional[str]
    draw: bool


class GameRunner:
    def __init__(self, board_size: int = 3) -> None:
        self.board_size = board_size

    def run(self, player1: PlayerDefinition, player2: PlayerDefinition) -> GameResult:
        board = TicTacToeBoard(self.board_size)
        agents = {
            player1.symbol: MinimaxAgent(player1.name, player1.symbol, player1.depth, player1.evaluator),
            player2.symbol: MinimaxAgent(player2.name, player2.symbol, player2.depth, player2.evaluator),
        }

        turn = 0
        steps: List[StepRecord] = []
        order = [player1.symbol, player2.symbol]

        while not board.game_over():
            symbol = order[turn % 2]
            agent = agents[symbol]

            start = perf_counter()
            move, score = agent.choose_move(board)
            duration_ms = (perf_counter() - start) * 1000

            row, col = move
            board.make_move(row, col, symbol)

            steps.append(
                StepRecord(
                    turn=turn + 1,
                    player=agent.name,
                    symbol=symbol,
                    move={"row": row, "col": col},
                    board_after_move=board.snapshot(),
                    score=score,
                    duration_ms=duration_ms,
                )
            )

            winner_symbol = board.winner()
            if winner_symbol:
                winner = player1.name if winner_symbol == player1.symbol else player2.name
                return GameResult(
                    steps=steps,
                    winner=winner,
                    winner_symbol=winner_symbol,
                    draw=False,
                )

            turn += 1

        # draw
        return GameResult(
            steps=steps,
            winner=None,
            winner_symbol=None,
            draw=True,
        )

