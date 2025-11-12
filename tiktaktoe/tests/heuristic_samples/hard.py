from typing import List


def evaluate(board: List[List[str]], symbol: str = "X", opponent_symbol: str = "O") -> float:
    """Hard difficulty: detects immediate wins/threats and values corners heavily."""
    size = len(board)
    score = 0.0

    def line_value(line: List[str]) -> float:
        if opponent_symbol not in line:
            if line.count(symbol) == size:
                return 1000
            return line.count(symbol) ** 3
        if symbol not in line:
            if line.count(opponent_symbol) == size:
                return -1000
            return -(line.count(opponent_symbol) ** 3)
        return 0

    rows = board
    cols = [[board[r][c] for r in range(size)] for c in range(size)]
    diag1 = [board[i][i] for i in range(size)]
    diag2 = [board[i][size - 1 - i] for i in range(size)]

    for line in rows + cols + [diag1, diag2]:
        score += line_value(line)

    corners = [
        board[0][0],
        board[0][size - 1],
        board[size - 1][0],
        board[size - 1][size - 1],
    ]
    for corner in corners:
        if corner == symbol:
            score += 5
        elif corner == opponent_symbol:
            score -= 5

    return score
