"""Batch evaluation utility for repeatable AI experiments."""

from __future__ import annotations

import argparse
import csv
import random
import time
from pathlib import Path

from montecarlo_2048.ai.mcts import MCTSAgent, SearchConfig
from montecarlo_2048.domain.engine import GameEngine
from montecarlo_2048.domain.model import GameState, legal_moves


def play_one_game(simulations: int, seed: int, max_turns: int = 20_000) -> dict[str, int | float]:
    engine = GameEngine(random.Random(seed))
    state = engine.new_game()
    agent = MCTSAgent(SearchConfig(simulations=simulations), seed=seed + 1)
    turns = 0
    started = time.perf_counter()

    while legal_moves(state) and turns < max_turns:
        action = agent.choose_action(state)
        if action is None:
            break
        state, _, changed = engine.step(state, action)
        if not changed:
            break
        turns += 1

    elapsed = time.perf_counter() - started
    return {
        "seed": seed,
        "simulations": simulations,
        "score": state.score,
        "max_tile": state.max_tile,
        "turns": turns,
        "won": int(state.won),
        "elapsed_seconds": round(elapsed, 4),
    }


def run_experiment(
    games: int,
    simulations: int,
    seed: int,
    output: Path,
) -> list[dict[str, int | float]]:

    results = []

    print(
        f"Starting evaluation: {games} games, "
        f"{simulations} simulations per move.",
        flush=True,
    )

    for game_index in range(games):
        game_number = game_index + 1

        print(f"\nRunning game {game_number}/{games}...", flush=True)

        start_time = time.perf_counter()

        result = play_one_game(
            simulations,
            seed + game_index,
        )

        elapsed = time.perf_counter() - start_time

        results.append(result)

        print(
            f"Game {game_number}/{games} completed | "
            f"Score: {result['score']} | "
            f"Max tile: {result['max_tile']} | "
            f"Time: {elapsed:.2f}s",
            flush=True,
        )

    output.parent.mkdir(parents=True, exist_ok=True)

    if results:
        with output.open("w", newline="", encoding="utf-8") as csv_file:
            writer = csv.DictWriter(
                csv_file,
                fieldnames=list(results[0].keys()),
            )
            writer.writeheader()
            writer.writerows(results)

    print(f"\nEvaluation completed. Results saved to: {output}", flush=True)

    return results

def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the 2048 MCTS agent.")
    parser.add_argument("--games", type=int, default=10)
    parser.add_argument("--simulations", type=int, default=300)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output", type=Path, default=Path("results/mcts_results.csv"))
    args = parser.parse_args()

    if args.games < 1:
        parser.error("--games must be at least 1")

    results = run_experiment(args.games, args.simulations, args.seed, args.output)
    scores = [int(result["score"]) for result in results]
    tiles = [int(result["max_tile"]) for result in results]
    wins = sum(int(result["won"]) for result in results)
    print(f"Games: {len(results)}")
    print(f"Mean score: {sum(scores) / len(scores):.1f}")
    print(f"Best score: {max(scores)}")
    print(f"Mean maximum tile: {sum(tiles) / len(tiles):.1f}")
    print(f"2048 wins: {wins}/{len(results)}")
    print(f"CSV written to: {args.output}")


if __name__ == "__main__":
    main()
