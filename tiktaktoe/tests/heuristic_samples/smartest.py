from typing import List


def evaluate(board: List[List[str]], symbol: str = "X", opponent_symbol: str = "O") -> float:
    """Smart fork-oriented heuristic."""
    size = len(board)
    score = 0.0

    rows = board
    cols = [[board[r][c] for r in range(size)] for c in range(size)]
    diag1 = [board[i][i] for i in range(size)]
    diag2 = [board[i][size - 1 - i] for i in range(size)]
    lines = rows + cols + [diag1, diag2]

    forks = 0
    opp_forks = 0

    for line in lines:
        my_marks = line.count(symbol)
        opp_marks = line.count(opponent_symbol)
        empties = size - my_marks - opp_marks

        if opp_marks == 0:
            score += my_marks ** 3
            if my_marks == size - 1 and empties == 1:
                score += 200  # immediate win
            if my_marks >= 2 and empties >= 2:
                forks += 1
        elif my_marks == 0:
            score -= opp_marks ** 3
            if opp_marks == size - 1 and empties == 1:
                score -= 200  # blockable threat
            if opp_marks >= 2 and empties >= 2:
                opp_forks += 1

    # Reward multiple simultaneous winning opportunities (forks)
    if forks >= 2:
        score += forks * 250
    if opp_forks >= 2:
        score -= opp_forks * 250

    # Center control
    if size % 2 == 1:
        center = board[size // 2][size // 2]
        if center == symbol:
            score += 50
        elif center == opponent_symbol:
            score -= 50

    # Corners and edges to create dual threats
    corners = [
        board[0][0],
        board[0][size - 1],
        board[size - 1][0],
        board[size - 1][size - 1],
    ]
    for corner in corners:
        if corner == symbol:
            score += 30
        elif corner == opponent_symbol:
            score -= 30

    edges = []
    for i in range(1, size - 1):
        edges.extend([board[0][i], board[size - 1][i], board[i][0], board[i][size - 1]])
    for edge in edges:
        if edge == symbol:
            score += 5
        elif edge == opponent_symbol:
            score -= 5

    return score
