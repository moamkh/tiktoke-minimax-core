from __future__ import annotations

import json
import signal
import subprocess
import sys
import time
import os
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[2]
TEST_DIR = Path(__file__).resolve().parent
RESULT_PATH = TEST_DIR / "sample_result.json"
PORT = int(os.getenv("TIKTAKTOE_PORT", "8010"))
SKIP_SERVER = os.getenv("TIKTAKTOE_SKIP_SERVER") == "1"
SESSION = requests.Session()
SESSION.trust_env = False


def start_server() -> subprocess.Popen:
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--port", str(PORT)],
        cwd=str(ROOT),
    )
    return process


def wait_for_healthz(timeout: float = 10.0) -> None:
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


def run_match() -> dict:
    payload = {
        "board_size": 3,
        "player1": {
            "name": "Aggressive X",
            "symbol": "X",
            "depth": 3,
            "heuristic": {"language": "python", "function_name": "evaluate"},
        },
        "player2": {
            "name": "Positional O",
            "symbol": "O",
            "depth": 3,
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
            timeout=30,
        )
    finally:
        for file in files.values():
            file[1].close()

    response.raise_for_status()
    result = response.json()
    RESULT_PATH.write_text(json.dumps(result, indent=2))
    return result


def validate_result(result: dict) -> None:
    if not result.get("steps"):
        raise AssertionError("API returned no steps.")
    if len(result["steps"]) < 5:
        raise AssertionError("Unexpectedly short game trace.")
    symbols = {step["symbol"] for step in result["steps"]}
    if symbols != {"X", "O"}:
        raise AssertionError(f"Unexpected symbols in result: {symbols}")


def launch_board_viewer(result_path: Path) -> None:
    if not result_path.exists():
        print(f"Result file not found, cannot launch viewer: {result_path}")
        return
    try:
        subprocess.run(
            [sys.executable, str(TEST_DIR / "board_viewer.py"), str(result_path)],
            check=False,
        )
    except Exception as exc:  # pragma: no cover - UI launch best-effort
        print(f"Failed to launch board viewer: {exc}")


def main() -> None:
    server = None if SKIP_SERVER else start_server()
    try:
        wait_for_healthz()
        game_result = run_match()
        validate_result(game_result)
        print(f"Saved result to {RESULT_PATH}")
    finally:
        if server is not None:
            server.send_signal(signal.SIGTERM)
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
    launch_board_viewer(RESULT_PATH)


if __name__ == "__main__":
    main()
