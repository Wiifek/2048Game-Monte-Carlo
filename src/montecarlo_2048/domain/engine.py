"""Stochastic environment operations for 2048."""

from __future__ import annotations

import random

from montecarlo_2048.domain.model import (
    BOARD_SIZE,
    Direction,
    GameState,
    apply_direction,
    legal_moves,
    with_spawn,
)


class GameEngine:
    """Owns random tile spawning and full state transitions."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()

    def new_game(self) -> GameState:
        state = GameState(tuple((0, 0, 0, 0) for _ in range(BOARD_SIZE)))
        return self.spawn_tile(self.spawn_tile(state))

    def spawn_tile(self, state: GameState) -> GameState:
        empty = [
            (row, column)
            for row in range(BOARD_SIZE)
            for column in range(BOARD_SIZE)
            if state.grid[row][column] == 0
        ]
        if not empty:
            return state
        row, column = self.rng.choice(empty)
        value = 4 if self.rng.random() < 0.1 else 2
        return with_spawn(state, row, column, value)

    def step(self, state: GameState, direction: Direction) -> tuple[GameState, int, bool]:
        moved = apply_direction(state, direction)
        if not moved.changed:
            return state, 0, False
        next_state = GameState(moved.grid, state.score + moved.score_delta)
        return self.spawn_tile(next_state), moved.score_delta, True

    @staticmethod
    def available_actions(state: GameState) -> list[Direction]:
        return legal_moves(state)
