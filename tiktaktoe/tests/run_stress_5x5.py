from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from statistics import mean

import requests

ROOT = Path(__file__).resolve().parents[2]
TEST_DIR = Path(__file__).resolve().parent
RESULT_PATH = TEST_DIR / "sample_result_5x5.json"
PORT = int(os.getenv("TIKTAKTOE_PORT", "8010"))
SKIP_SERVER = os.getenv("TIKTAKTOE_SKIP_SERVER") == "1"
BOARD_SIZE = int(os.getenv("TIKTAKTOE_BOARD_SIZE", "5"))
MATCH_COUNT = int(os.getenv("TIKTAKTOE_STRESS_MATCHES", "5"))

SESSION = requests.Session()
SESSION.trust_env = False


def start_server() -> subprocess.Popen:
    return subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", str(PORT)],
        cwd=str(ROOT),
    )


def wait_for_healthz(timeout: float = 15.0) -> None:
    deadline = time.time() + timeout
    url = f"http://127.0.0.1:{PORT}/healthz"
    last_error: Exception | None = None
    while time.time() < deadline:
        try:
            resp = SESSION.get(url, timeout=1)
        except requests.RequestException as exc:
            last_error = exc
            time.sleep(0.2)
            continue
        if resp.status_code == 200:
            return
        last_error = RuntimeError(f"Unexpected status {resp.status_code}")
        time.sleep(0.2)
    if last_error:
        raise RuntimeError(f"Server did not become healthy: {last_error}") from last_error
    raise RuntimeError("Server did not become healthy in time.")


def run_match(match_id: int) -> dict:
    payload = {
        "board_size": BOARD_SIZE,
        "player1": {
            "name": f"Aggressive X #{match_id}",
            "symbol": "X",
            "depth": 4,
            "heuristic": {"language": "python", "function_name": "evaluate"},
        },
        "player2": {
            "name": f"Positional O #{match_id}",
            "symbol": "O",
            "depth": 4,
            "heuristic": {"language": "python", "function_name": "evaluate"},
        },
    }

    samples_dir = TEST_DIR / "heuristic_samples"
    files = {
        "player1_code": (
            "aggressive.py",
            open(samples_dir / "aggressive.py", "rb"),
            "text/x-python",
        ),
        "player2_code": (
            "positional.py",
            open(samples_dir / "positional.py", "rb"),
            "text/x-python",
        ),
    }

    try:
        response = SESSION.post(
            f"http://127.0.0.1:{PORT}/api/v1/play",
            data={"payload": json.dumps(payload)},
            files=files,
            timeout=60,
        )
    finally:
        for file in files.values():
            file[1].close()

    response.raise_for_status()
    return response.json()


def validate_result(result: dict) -> None:
    if result.get("board_size") != BOARD_SIZE:
        raise AssertionError(f"Expected board_size {BOARD_SIZE}, got {result.get('board_size')}")
    if result.get("steps") is None or len(result["steps"]) < BOARD_SIZE:
        raise AssertionError("Stress test result is too short to be valid.")


def main() -> None:
    if BOARD_SIZE not in {3, 5, 7}:
        raise SystemExit("TIKTAKTOE_BOARD_SIZE must be one of 3, 5, or 7.")
    server = None if SKIP_SERVER else start_server()
    try:
        wait_for_healthz()
        all_results = []
        for match_id in range(1, MATCH_COUNT + 1):
            result = run_match(match_id)
            validate_result(result)
            all_results.append(result)

        avg_duration = mean(
            step["duration_ms"]
            for result in all_results
            for step in result["steps"]
        )
        summary = {
            "board_size": BOARD_SIZE,
            "matches": MATCH_COUNT,
            "average_step_duration_ms": avg_duration,
            "results": all_results,
        }
        RESULT_PATH.write_text(json.dumps(summary, indent=2))
        print(f"Saved stress test summary to {RESULT_PATH}")
    finally:
        if server is not None:
            server.send_signal(signal.SIGTERM)
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()


if __name__ == "__main__":
    main()
