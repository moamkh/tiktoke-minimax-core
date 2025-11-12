import math
from typing import List, Optional


def check_winner(position: List[List[str]]) -> Optional[str]:
    n = len(position)
    for i in range(n):
        if all(position[i][j] == position[i][0] and position[i][0] != "-" for j in range(n)):
            return position[i][0]
    for j in range(n):
        if all(position[i][j] == position[0][j] and position[0][j] != "-" for i in range(n)):
            return position[0][j]
    if all(position[i][i] == position[0][0] and position[0][0] != "-" for i in range(n)):
        return position[0][0]
    if all(position[i][n - 1 - i] == position[0][n - 1] and position[0][n - 1] != "-" for i in range(n)):
        return position[0][n - 1]
    return None


def evaluate(position: List[List[str]]) -> float:
    score = 0
    n = len(position)
    # Check rows
    for i in range(n):
        row = position[i]
        if "X" in row and "O" not in row:
            score += 100
            for pos in row:
                if pos == "X":
                    score += 50
        elif "O" in row and "X" not in row:
            score -= 100
            for pos in row:
                if pos == "O":
                    score -= 50
        else:
            for pos in row:
                if pos == "X":
                    score += 1
                elif pos == "O":
                    score -= 1
    # Check columns
    for j in range(n):
        col = [position[i][j] for i in range(n)]
        if "X" in col and "O" not in col:
            score += 100
            for pos in col:
                if pos == "X":
                    score += 50
        elif "O" in col and "X" not in col:
            score -= 100
            for pos in col:
                if pos == "O":
                    score -= 50
        else:
            for pos in col:
                if pos == "X":
                    score += 1
                elif pos == "O":
                    score -= 1
    # Check diagonals
    diag1 = [position[i][i] for i in range(n)]
    diag2 = [position[i][n - i - 1] for i in range(n)]
    if "X" in diag1 and "O" not in diag1:
        score += 100
        for pos in diag1:
            if pos == "X":
                score += 50
    elif "O" in diag1 and "X" not in diag1:
        score -= 100
        for pos in diag1:
            if pos == "O":
                score -= 50
    else:
        for pos in diag1:
            if pos == "X":
                score += 1
            elif pos == "O":
                score -= 1
    if "X" in diag2 and "O" not in diag2:
        score += 100
        for pos in diag2:
            if pos == "X":
                score += 50
    elif "O" in diag2 and "X" not in diag2:
        score -= 100
        for pos in diag2:
            if pos == "O":
                score -= 50
    else:
        for pos in diag2:
            if pos == "X":
                score += 1
            elif pos == "O":
                score -= 1

    # Check center
    if n % 2 != 0:
        center = position[math.ceil(n / 2) - 1][math.ceil(n / 2) - 1]
        if center == "X":
            score += 150
        elif center == "O":
            score -= 150

    # Check corners
    corners = [position[0][0], position[0][n - 1], position[n - 1][0], position[n - 1][n - 1]]
    for corner in corners:
        if corner == "X":
            score += 150
        elif corner == "O":
            score -= 150

    st = check_winner(position)
    if st == "X":
        score += 1000
    if st == "O":
        score -= 1000

    return float(score)
