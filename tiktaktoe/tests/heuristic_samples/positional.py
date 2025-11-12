from typing import List


def evaluate(board: List[List[str]], symbol: str = "X", opponent_symbol: str = "O") -> float:
    """Reward corner/center control and penalize immediate threats."""
    size = len(board)
    score = 0.0

    # Weight matrix prioritizing center and corners.
    weights = [[3 for _ in range(size)] for _ in range(size)]
    if size >= 3:
        weights[0][0] = weights[0][size - 1] = weights[size - 1][0] = weights[size - 1][size - 1] = 5
        mid = size // 2
        weights[mid][mid] = 6

    for r in range(size):
        for c in range(size):
            if board[r][c] == symbol:
                score += weights[r][c]
            elif board[r][c] == opponent_symbol:
                score -= weights[r][c]

    # Reward imminent winning lines, penalize threats.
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

    return float(score)
