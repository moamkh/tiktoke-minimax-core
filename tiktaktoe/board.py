from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Sequence, Tuple

Symbol = str
Move = Tuple[int, int]


@dataclass
class TicTacToeBoard:
    """Mutable Tic-Tac-Toe board helper."""

    size: int
    grid: List[List[Symbol]] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.grid:
            self.grid = [["-" for _ in range(self.size)] for _ in range(self.size)]

    def clone(self) -> "TicTacToeBoard":
        return TicTacToeBoard(self.size, [row[:] for row in self.grid])

    def make_move(self, row: int, col: int, symbol: Symbol) -> None:
        if self.grid[row][col] != "-":
            raise ValueError(f"Cell ({row}, {col}) is already occupied.")
        self.grid[row][col] = symbol

    def available_moves(self) -> List[Move]:
        return [
            (row, col)
            for row in range(self.size)
            for col in range(self.size)
            if self.grid[row][col] == "-"
        ]

    def winner(self) -> Optional[Symbol]:
        lines: List[Sequence[Symbol]] = []

        # Rows and columns
        lines.extend(self.grid)
        lines.extend([[self.grid[r][c] for r in range(self.size)] for c in range(self.size)])

        # Diagonals
        lines.append([self.grid[i][i] for i in range(self.size)])
        lines.append([self.grid[i][self.size - i - 1] for i in range(self.size)])

        for line in lines:
            if line.count(line[0]) == self.size and line[0] != "-":
                return line[0]
        return None

    def is_full(self) -> bool:
        return all(cell != "-" for row in self.grid for cell in row)

    def game_over(self) -> bool:
        return self.is_full() or self.winner() is not None

    def snapshot(self) -> List[List[Symbol]]:
        """Return an immutable snapshot of the board state."""
        return [row[:] for row in self.grid]
