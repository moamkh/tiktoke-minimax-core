# Tic-Tac-Toe Minimax Arena

Backend service that pits two custom Tic-Tac-Toe heuristics against each other
using a minimax engine. Every game is deterministic and the API responds with
the move-by-move breakdown, timing data, heuristic scores, and the outcome.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Once the server is running, call `POST /api/v1/play` using `multipart/form-data`
so heuristic code can be uploaded as files. Provide JSON metadata in the
`payload` field and attach two files named `player1_code` and `player2_code`.
See `docs/heuristics.md` for the full schema. The response now includes the
board dimension (`board_size`) along with the move-by-move trace.

## Project layout

```
tiktaktoe/
  board.py          # Board representation and helpers
  agents.py         # Minimax agent wrapper
  minimax.py        # Alpha-beta minimax implementation
  runner.py         # Game orchestration and telemetry
  heuristics/       # Loader architecture (Python today, extensible later)
docs/heuristics.md  # How to supply heuristics
main.py             # FastAPI service exposing /api/v1/play
```

All reusable logic lives under `tiktaktoe` so other entrypoints (CLI,
batch simulations, future runtimes) can reuse the same building blocks.

## Utilities

- `python tiktaktoe/tests/run_local_match.py` — spins up the API, plays a sample match,
  and writes `tiktaktoe/tests/sample_result.json` (used by the Tk viewer).
- `python tiktaktoe/tests/run_stress_5x5.py` — runs multiple 5x5 matches (configurable via
  env vars like `TIKTAKTOE_STRESS_MATCHES`) and stores aggregated results in
  `tiktaktoe/tests/sample_result_5x5.json`.
- `python tiktaktoe/tests/board_viewer.py [result.json]` — launches a small Tkinter UI with
  previous/next arrows to step through any recorded game.
- `python tiktaktoe/tests/run_custom_test.py` — simple Tk UI to pick a board size (3–6),
  pick heuristics (Dumb/Easy/Medium/Hard/Aggressive/Positional/Smartest) from `tests/heuristic_samples`, run the core
  engine locally, and inspect step timings plus winner/draw status. The “View Board” button launches the replay UI for
  the latest match.
