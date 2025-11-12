# Authoring heuristic functions

The `/api/v1/play` endpoint expects both players to supply their own heuristic function.  
Each heuristic is bundled inside the request payload together with metadata that
describes the language and function name. The backend currently supports **Python**
and is designed so additional runtimes (C++/Java) can be registered later without
changing the API.

## Request snippet

The endpoint now expects a `multipart/form-data` request. Metadata stays in a JSON
payload while the heuristic source is supplied as two uploaded files.

```bash
curl -X POST http://localhost:8000/api/v1/play ^
  -F "payload={
    \"board_size\": 3,
    \"player1\": {
      \"name\": \"Aggressive X\",
      \"symbol\": \"X\",
      \"depth\": 3,
      \"heuristic\": {\"language\": \"python\", \"function_name\": \"evaluate_x\"}
    },
    \"player2\": {
      \"name\": \"Defensive O\",
      \"heuristic\": {\"language\": \"python\"}
    }
  }" ^
  -F "player1_code=@path/to/player1.py" ^
  -F "player2_code=@path/to/player2.py" ^
  -F "player1_depth=5" ^
  -F "player2_depth=4"
```

`payload` must be valid JSON (no trailing commas). `player1_code` and
`player2_code` should be UTF-8 encoded files containing the heuristic functions.
Only odd board sizes (3, 5, or 7) are accepted. Optional `player*_depth` form fields let you override the minimax depth
per player without editing the JSON payload (allowed range 1–9).

## Function signature

Python heuristics must expose a callable named via `function_name`
(default: `evaluate`). The function must accept **at least** the board state:

```python
def evaluate(board):
    ...
```

Optional arguments are available when you need to reason about which side the
function is evaluating:

```python
def evaluate(board, symbol):
    ...

def evaluate(board, symbol, opponent_symbol):
    ...
```

Arguments:

| name | type | description |
| ---- | ---- | ----------- |
| `board` | `List[List[str]]` | Snapshot of the board using `"X"`, `"O"`, and `"-"`. |
| `symbol` | `str` | (Optional) Symbol controlled by the player (`"X"` or `"O"`). |
| `opponent_symbol` | `str` | (Optional) The opposing symbol. |

The return value must be numeric. Larger numbers are interpreted as
better positions for the uploading player.

### Response payload

Every successful call now echoes the board dimension so logs can be correlated:

```json
{
  "winner": "Aggressive X",
  "winner_symbol": "X",
  "draw": false,
  "board_size": 3,
  "steps": [
    ...
  ]
}
```

## Capabilities and limitations

- You can import any Python standard-library modules inside the uploaded code.
- The code is executed per request, so keep module-level work light.
- Avoid long-running initialization; the backend already measures execution
  time per move and includes it in the response.
- At the moment each heuristic runs inside the FastAPI process. When additional
  languages are required, implement and register a loader inside
  `tiktaktoe/heuristics/registry.py` that knows how to compile or proxy the
  new runtime.

## Example heuristic (Python)

```python
import math

def evaluate(board, symbol, opponent_symbol):
    size = len(board)
    score = 0
    lines = []

    lines.extend(board)  # rows
    lines.extend([[board[r][c] for r in range(size)] for c in range(size)])  # columns
    lines.append([board[i][i] for i in range(size)])
    lines.append([board[i][size - 1 - i] for i in range(size)])

    for line in lines:
        if opponent_symbol not in line:
            score += line.count(symbol) ** 2
        if symbol not in line:
            score -= line.count(opponent_symbol) ** 2

    # prefer center
    if size % 2 == 1 and board[size // 2][size // 2] == symbol:
        score += 3

    return float(score)
```

Send the stringified version of the function (with newline escapes) inside the
`code` field of the request.
