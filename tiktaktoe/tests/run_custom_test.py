from __future__ import annotations

import json
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
from typing import Optional

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TEST_DIR = Path(__file__).resolve().parent
RESULT_CACHE = TEST_DIR / "custom_result.json"

from tiktaktoe.runner import GameRunner, PlayerDefinition
from tiktaktoe.tests.heuristic_loader import list_heuristics, load_heuristic


class CustomTestApp:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Run Custom Tic-Tac-Toe Test")
        self.root.resizable(False, False)

        self.board_size: Optional[int] = None
        self.last_result_dict: Optional[dict] = None
        self.heuristic_options = list_heuristics()
        if len(self.heuristic_options) < 2:
            messagebox.showerror(
                "Missing heuristics",
                "Please add at least two heuristic samples under tests/heuristic_samples.",
            )
            self.root.destroy()
            raise SystemExit(1)
        self.heuristic_map = {entry["label"]: entry["id"] for entry in self.heuristic_options}

        self._build_controls()

    def _build_controls(self) -> None:
        main = ttk.Frame(self.root, padding=10)
        main.grid(row=0, column=0, sticky="nsew")

        ttk.Label(main, text="Board size (3,5,7):").grid(row=0, column=0, sticky="w")
        self.board_var = tk.StringVar(value="3")
        ttk.Entry(main, textvariable=self.board_var, width=5).grid(row=0, column=1, padx=(5, 0))

        ttk.Label(main, text="Player 1 Heuristic:").grid(row=1, column=0, pady=(8, 0), sticky="w")
        options = [entry["label"] for entry in self.heuristic_options]
        self.player1_var = tk.StringVar(value=options[0])
        self.player2_var = tk.StringVar(value=options[1] if len(options) > 1 else options[0])
        ttk.Combobox(main, textvariable=self.player1_var, values=options, state="readonly", width=25).grid(
            row=1, column=1, columnspan=3, pady=(8, 0), sticky="w"
        )

        ttk.Label(main, text="Player 2 Heuristic:").grid(row=2, column=0, pady=(8, 0), sticky="w")
        ttk.Combobox(main, textvariable=self.player2_var, values=options, state="readonly", width=25).grid(
            row=2, column=1, columnspan=3, pady=(8, 0), sticky="w"
        )

        ttk.Button(main, text="Run Match", command=self.run_match).grid(row=3, column=0, pady=(10, 0), sticky="w")
        self.view_button = ttk.Button(main, text="View Board", command=self.view_board, state=tk.DISABLED)
        self.view_button.grid(row=3, column=1, padx=8, pady=(10, 0), sticky="w")

        ttk.Label(main, text="Result:").grid(row=4, column=0, pady=(10, 0), sticky="w")
        self.result_var = tk.StringVar(value="No match executed yet.")
        ttk.Label(main, textvariable=self.result_var, font=("Arial", 11, "bold")).grid(
            row=4, column=1, columnspan=3, pady=(10, 0), sticky="w"
        )

        ttk.Label(main, text="Steps (duration per move):").grid(row=5, column=0, columnspan=4, pady=(10, 0), sticky="w")
        self.steps_list = tk.Listbox(main, width=80, height=12)
        self.steps_list.grid(row=6, column=0, columnspan=4, pady=(5, 0))

    def run_match(self) -> None:
        try:
            board_size = int(self.board_var.get())
            if board_size not in {3, 5, 7}:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid size", "Board size must be one of 3, 5, or 7.")
            return

        p1_label = self.player1_var.get()
        p2_label = self.player2_var.get()
        if p1_label == p2_label:
            messagebox.showerror("Select heuristics", "Choose different heuristics for Player 1 and Player 2.")
            return

        try:
            p1_eval = load_heuristic(self.heuristic_map[p1_label])
            p2_eval = load_heuristic(self.heuristic_map[p2_label])
        except Exception as exc:
            messagebox.showerror("Heuristic error", f"Failed to load heuristic: {exc}")
            return

        self.board_size = board_size
        runner = GameRunner(board_size)
        result = runner.run(
            PlayerDefinition(p1_label, "X", p1_eval),
            PlayerDefinition(p2_label, "O", p2_eval),
        )
        self.display_result(result)

    def display_result(self, result) -> None:
        self.steps_list.delete(0, tk.END)
        for step in result.steps:
            self.steps_list.insert(
                tk.END,
                (
                    f"Turn {step.turn}: {step.player} ({step.symbol}) "
                    f"r{step.move['row']},c{step.move['col']} "
                    f"score={step.score:.1f} duration={step.duration_ms:.2f} ms"
                ),
            )

        if result.draw:
            status = f"Draw on {len(result.steps)} moves."
        else:
            status = f"Winner: {result.winner} ({result.winner_symbol})"
        self.result_var.set(status)

        self.last_result_dict = {
            "winner": result.winner,
            "winner_symbol": result.winner_symbol,
            "draw": result.draw,
            "board_size": self.board_size,
            "steps": [
                {
                    "turn": step.turn,
                    "player": step.player,
                    "symbol": step.symbol,
                    "move": step.move,
                    "board_after_move": step.board_after_move,
                    "score": step.score,
                    "duration_ms": step.duration_ms,
                }
                for step in result.steps
            ],
        }
        RESULT_CACHE.write_text(json.dumps(self.last_result_dict, indent=2))
        self.view_button.config(state=tk.NORMAL)

    def view_board(self) -> None:
        if not self.last_result_dict:
            messagebox.showinfo("No match", "Run a match before opening the board viewer.")
            return
        try:
            subprocess.Popen(
                [sys.executable, str(TEST_DIR / "board_viewer.py"), str(RESULT_CACHE)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception as exc:  # pragma: no cover - UI launch best effort
            messagebox.showerror("Launch failed", f"Could not open board viewer:\n{exc}")

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    CustomTestApp().run()
