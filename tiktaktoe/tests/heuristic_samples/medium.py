from typing import List


def evaluate(board: List[List[str]], symbol: str = "X", opponent_symbol: str = "O") -> float:
    """Medium difficulty: rewards lines without opponent pieces plus center control."""
    size = len(board)
    score = 0.0

    lines = []
    lines.extend(board)
    lines.extend([[board[r][c] for r in range(size)] for c in range(size)])
    lines.append([board[i][i] for i in range(size)])
    lines.append([board[i][size - 1 - i] for i in range(size)])

    for line in lines:
        if opponent_symbol not in line:
            score += line.count(symbol) ** 2
        if symbol not in line:
            score -= line.count(opponent_symbol) ** 2

    if size % 2 == 1 and board[size // 2][size // 2] == symbol:
        score += 3
    return score
