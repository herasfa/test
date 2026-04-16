from __future__ import annotations

import random
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tkinter import messagebox


WIDTH = 8
HEIGHT = 8
FOOD_GOAL = 5
MAX_TURNS = 40
TREE_COUNT = 8
TRAP_COUNT = 6


Position = tuple[int, int]


@dataclass
class GameState:
    player: Position
    foods: set[Position]
    traps: set[Position]
    trees: set[Position]
    score: int
    turn: int
    finished: bool
    result: str


def random_cell(excluded: set[Position]) -> Position:
    while True:
        pos = (random.randint(0, WIDTH - 1), random.randint(0, HEIGHT - 1))
        if pos not in excluded:
            return pos


def spawn_many(count: int, excluded: set[Position]) -> set[Position]:
    points: set[Position] = set()
    while len(points) < count:
        points.add(random_cell(excluded | points))
    return points


def build_initial_state() -> GameState:
    player = (WIDTH // 2, HEIGHT // 2)
    trees = spawn_many(TREE_COUNT, {player})
    traps = spawn_many(TRAP_COUNT, {player} | trees)
    foods = spawn_many(1, {player} | trees | traps)
    return GameState(
        player=player,
        foods=foods,
        traps=traps,
        trees=trees,
        score=0,
        turn=1,
        finished=False,
        result="ongoing",
    )


def apply_move(pos: Position, direction: str) -> Position:
    x, y = pos
    if direction == "up":
        y -= 1
    elif direction == "down":
        y += 1
    elif direction == "left":
        x -= 1
    elif direction == "right":
        x += 1
    return max(0, min(x, WIDTH - 1)), max(0, min(y, HEIGHT - 1))


def write_log(result: str, score: int, turn: int) -> None:
    log_dir = Path("output/logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "nuguri_last_run.log"
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_path.write_text(
        f"time={timestamp}\nresult={result}\nscore={score}\nturn={turn}\n",
        encoding="utf-8",
    )


class NuguriGameGUI:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Nuguri Game")
        self.state = build_initial_state()

        self.status_var = tk.StringVar()
        self.message_var = tk.StringVar(value="Move the nuguri with buttons or arrow keys.")

        self._build_ui()
        self._bind_keys()
        self._redraw()

    def _build_ui(self) -> None:
        frame = tk.Frame(self.root, padx=12, pady=12)
        frame.pack()

        top = tk.Frame(frame)
        top.pack(fill="x", pady=(0, 8))

        tk.Label(top, textvariable=self.status_var, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        tk.Label(top, textvariable=self.message_var, fg="#333333", font=("Segoe UI", 10)).pack(anchor="w")

        board_frame = tk.Frame(frame, bd=1, relief="solid")
        board_frame.pack()

        self.cells: list[list[tk.Label]] = []
        for y in range(HEIGHT):
            row_widgets: list[tk.Label] = []
            for x in range(WIDTH):
                cell = tk.Label(
                    board_frame,
                    text=" ",
                    width=3,
                    height=1,
                    font=("Consolas", 13, "bold"),
                    bd=1,
                    relief="ridge",
                )
                cell.grid(row=y, column=x, sticky="nsew")
                row_widgets.append(cell)
            self.cells.append(row_widgets)

        controls = tk.Frame(frame, pady=10)
        controls.pack()

        tk.Button(controls, text="Up", width=5, command=lambda: self.move("up")).grid(row=0, column=1, padx=2, pady=2)
        tk.Button(controls, text="Left", width=5, command=lambda: self.move("left")).grid(row=1, column=0, padx=2, pady=2)
        tk.Button(controls, text="Down", width=5, command=lambda: self.move("down")).grid(row=1, column=1, padx=2, pady=2)
        tk.Button(controls, text="Right", width=5, command=lambda: self.move("right")).grid(row=1, column=2, padx=2, pady=2)
        tk.Button(controls, text="Restart", width=10, command=self.restart).grid(row=2, column=0, columnspan=3, pady=(6, 2))

        legend = tk.Label(
            frame,
            text="N: Nuguri   F: Food   X: Trap   #: Tree",
            font=("Segoe UI", 9),
            fg="#555555",
        )
        legend.pack(pady=(4, 0))

    def _bind_keys(self) -> None:
        self.root.bind("<Up>", lambda _: self.move("up"))
        self.root.bind("<Down>", lambda _: self.move("down"))
        self.root.bind("<Left>", lambda _: self.move("left"))
        self.root.bind("<Right>", lambda _: self.move("right"))
        self.root.bind("<w>", lambda _: self.move("up"))
        self.root.bind("<s>", lambda _: self.move("down"))
        self.root.bind("<a>", lambda _: self.move("left"))
        self.root.bind("<d>", lambda _: self.move("right"))

    def restart(self) -> None:
        self.state = build_initial_state()
        self.message_var.set("New game started.")
        self._redraw()

    def _redraw(self) -> None:
        s = self.state
        self.status_var.set(f"Turn {s.turn}/{MAX_TURNS}   Score {s.score}/{FOOD_GOAL}")
        for y in range(HEIGHT):
            for x in range(WIDTH):
                p = (x, y)
                cell = self.cells[y][x]
                if p == s.player:
                    self._paint(cell, "N", "#ffcc66", "#2f2f2f")
                elif p in s.trees:
                    self._paint(cell, "#", "#a3d9a5", "#1f3b1f")
                elif p in s.foods:
                    self._paint(cell, "F", "#ffe38a", "#5a3b00")
                elif p in s.traps:
                    self._paint(cell, "X", "#ffb3b3", "#7a0000")
                else:
                    self._paint(cell, " ", "#f3f3f3", "#333333")

    @staticmethod
    def _paint(cell: tk.Label, text: str, bg: str, fg: str) -> None:
        cell.config(text=text, bg=bg, fg=fg)

    def move(self, direction: str) -> None:
        s = self.state
        if s.finished:
            return

        next_pos = apply_move(s.player, direction)
        if next_pos in s.trees:
            self.message_var.set("A tree blocks the way.")
            return

        s.player = next_pos

        if s.player in s.traps:
            s.finished = True
            s.result = "lose_trap"
            self.message_var.set("A trap got you. Game over.")
            self._redraw()
            self._finish_dialog("Game Over", "A trap got you.")
            return

        if s.player in s.foods:
            s.foods.remove(s.player)
            s.score += 1
            self.message_var.set("Yum! You found food.")
            if s.score >= FOOD_GOAL:
                s.finished = True
                s.result = "win"
                self._redraw()
                self._finish_dialog("You Win!", "You collected enough food.")
                return
            occupied = {s.player} | s.trees | s.traps | s.foods
            s.foods.add(random_cell(occupied))

        if s.turn >= MAX_TURNS:
            s.finished = True
            s.result = "lose_time"
            self.message_var.set("Night fell before enough food was collected.")
            self._redraw()
            self._finish_dialog("Time Over", "Night fell before you could gather enough food.")
            return

        s.turn += 1
        self._redraw()

    def _finish_dialog(self, title: str, text: str) -> None:
        write_log(self.state.result, self.state.score, self.state.turn)
        messagebox.showinfo(title, f"{text}\n\nLog: output/logs/nuguri_last_run.log")


def main() -> None:
    random.seed()
    root = tk.Tk()
    app = NuguriGameGUI(root)
    root.protocol(
        "WM_DELETE_WINDOW",
        lambda: (
            write_log("quit", app.state.score, app.state.turn),
            root.destroy(),
        ),
    )
    root.mainloop()


if __name__ == "__main__":
    main()
