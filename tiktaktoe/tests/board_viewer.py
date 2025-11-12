from __future__ import annotations

import json
import sys
import tkinter as tk
from pathlib import Path
from typing import List


class BoardViewer:
    def __init__(self, result: dict) -> None:
        self.result = result
        self.steps = result["steps"]
        self.board_size = result.get("board_size") or len(self.steps[0]["board_after_move"])
        self.index = 0

        self.root = tk.Tk()
        self.root.title("Tic-Tac-Toe Replay")
        self.root.resizable(False, False)

        self.info_var = tk.StringVar()
        self.info_label = tk.Label(self.root, textvariable=self.info_var, font=("Arial", 12, "bold"))
        self.info_label.grid(row=0, column=0, columnspan=self.board_size, pady=(10, 5))

        self.cells: List[List[tk.Label]] = []
        for r in range(self.board_size):
            row_widgets = []
            for c in range(self.board_size):
                lbl = tk.Label(
                    self.root,
                    text="-",
                    width=4,
                    height=2,
                    font=("Courier", 18, "bold"),
                    relief="groove",
                    borderwidth=2,
                )
                lbl.grid(row=r + 1, column=c, padx=3, pady=3)
                row_widgets.append(lbl)
            self.cells.append(row_widgets)

        nav_frame = tk.Frame(self.root)
        nav_frame.grid(row=self.board_size + 1, column=0, columnspan=self.board_size, pady=(5, 10))
        self.prev_button = tk.Button(nav_frame, text="←", width=5, command=self.prev_step)
        self.prev_button.pack(side=tk.LEFT, padx=10)
        self.next_button = tk.Button(nav_frame, text="→", width=5, command=self.next_step)
        self.next_button.pack(side=tk.LEFT, padx=10)

        self.status_var = tk.StringVar()
        self.status_label = tk.Label(self.root, textvariable=self.status_var, font=("Arial", 11))
        self.status_label.grid(row=self.board_size + 2, column=0, columnspan=self.board_size, pady=(0, 10))

        self.update_view()

    def prev_step(self) -> None:
        if self.index > 0:
            self.index -= 1
            self.update_view()

    def next_step(self) -> None:
        if self.index < len(self.steps) - 1:
            self.index += 1
            self.update_view()

    def update_view(self) -> None:
        step = self.steps[self.index]
        board = step["board_after_move"]
        for r in range(self.board_size):
            for c in range(self.board_size):
                value = board[r][c] if r < len(board) and c < len(board[r]) else "-"
                self.cells[r][c].config(text=value)

        info_text = (
            f"Move {step['turn']}/{len(self.steps)} "
            f"- {step['player']} ({step['symbol']}) "
            f"r{step['move']['row']},c{step['move']['col']} "
            f"score={step['score']:.1f} "
            f"duration={step['duration_ms']:.2f} ms"
        )
        self.info_var.set(info_text)

        self.prev_button.config(state=tk.NORMAL if self.index > 0 else tk.DISABLED)
        self.next_button.config(state=tk.NORMAL if self.index < len(self.steps) - 1 else tk.DISABLED)
        self.status_var.set(self._result_status())

    def _result_status(self) -> str:
        if self.result.get("draw"):
            return f"Result: Draw on {self.board_size}x{self.board_size}"
        if self.result.get("winner"):
            symbol = self.result.get("winner_symbol")
            return f"Winner: {self.result['winner']} ({symbol})"
        return "Result: In progress"

    def run(self) -> None:
        self.root.mainloop()


def load_result(file_path: Path) -> dict:
    data = json.loads(file_path.read_text())
    steps = data.get("steps", [])
    if not steps:
        raise ValueError("No steps found in result file.")
    return data


def main() -> None:
    if len(sys.argv) > 1:
        file_path = Path(sys.argv[1]).resolve()
    else:
        file_path = Path(__file__).resolve().parent / "sample_result.json"

    if not file_path.exists():
        raise SystemExit(f"Result file not found: {file_path}")

    result = load_result(file_path)
    viewer = BoardViewer(result)
    viewer.run()


if __name__ == "__main__":
    main()
