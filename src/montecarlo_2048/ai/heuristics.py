"""Rollout evaluation functions for the 2048 search agent."""

from __future__ import annotations

import math

from montecarlo_2048.domain.model import GameState


def evaluate_state(state: GameState) -> float:
    """Evaluate a board using empty space, smoothness, and corner occupancy.

    This is a rollout heuristic, not a learned value function. The score is
    intentionally expressed on a stable logarithmic scale.
    """
    logs = [
        [math.log2(value) if value else 0.0 for value in row]
        for row in state.grid
    ]
    smoothness = 0.0

    for row in range(4):
        for column in range(4):
            current = state.grid[row][column]
            if not current:
                continue
            if row < 3 and state.grid[row + 1][column]:
                smoothness -= abs(logs[row][column] - logs[row + 1][column])
            if column < 3 and state.grid[row][column + 1]:
                smoothness -= abs(logs[row][column] - logs[row][column + 1])

    maximum = state.max_tile
    corners = (
        state.grid[0][0],
        state.grid[0][3],
        state.grid[3][0],
        state.grid[3][3],
    )
    corner_bonus = 1.0 if maximum in corners else 0.0

    return (
        2.8 * state.empty_count
        + 0.18 * smoothness
        + 2.0 * corner_bonus
        + 0.03 * math.log2(maximum or 1)
    )
