from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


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
    )


def draw(state: GameState) -> None:
    print("\n" + "=" * 32)
    print(f"Turn {state.turn}/{MAX_TURNS} | Score {state.score}/{FOOD_GOAL}")
    print("Move: W/A/S/D | Quit: Q")
    print("=" * 32)
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            p = (x, y)
            if p == state.player:
                row.append("N")  # N: Nuguri (raccoon)
            elif p in state.trees:
                row.append("#")
            elif p in state.foods:
                row.append("F")
            elif p in state.traps:
                row.append("X")
            else:
                row.append(".")
        print(" ".join(row))
    print()


def apply_move(pos: Position, command: str) -> Position:
    x, y = pos
    if command == "w":
        y -= 1
    elif command == "s":
        y += 1
    elif command == "a":
        x -= 1
    elif command == "d":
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


def main() -> None:
    random.seed()
    state = build_initial_state()
    result = "quit"

    while True:
        draw(state)
        command = input("Command> ").strip().lower()
        if command == "q":
            result = "quit"
            print("You left the forest.")
            break
        if command not in {"w", "a", "s", "d"}:
            print("Invalid input. Use W/A/S/D or Q.")
            continue

        next_pos = apply_move(state.player, command)
        if next_pos in state.trees:
            print("A tree blocks the way.")
            continue

        state.player = next_pos

        if state.player in state.traps:
            result = "lose_trap"
            print("A trap got you. Game over.")
            break

        if state.player in state.foods:
            state.foods.remove(state.player)
            state.score += 1
            print("Yum! You found food.")
            if state.score >= FOOD_GOAL:
                result = "win"
                print("You collected enough food. You win!")
                break
            occupied = {state.player} | state.trees | state.traps | state.foods
            state.foods.add(random_cell(occupied))

        if state.turn >= MAX_TURNS:
            result = "lose_time"
            print("Night fell before you could gather enough food.")
            break

        state.turn += 1

    write_log(result=result, score=state.score, turn=state.turn)
    print("Run log saved: output/logs/nuguri_last_run.log")


if __name__ == "__main__":
    main()
