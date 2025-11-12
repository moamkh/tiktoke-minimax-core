from typing import List


def evaluate(board: List[List[str]], symbol: str = "X", opponent_symbol: str = "O") -> float:
    """Easy difficulty: counts pieces and prefers empty spaces."""
    score = 0.0
    for row in board:
        for cell in row:
            if cell == symbol:
                score += 1
            elif cell == opponent_symbol:
                score -= 1
    return score
