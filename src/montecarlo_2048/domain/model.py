"""Immutable game-state model and canonical 2048 transition rules."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import TypeAlias

Grid: TypeAlias = tuple[tuple[int, ...], ...]
BOARD_SIZE = 4
TARGET_TILE = 2048


class Direction(str, Enum):
    """A player action."""

    UP = "up"
    DOWN = "down"
    LEFT = "left"
    RIGHT = "right"


@dataclass(frozen=True, slots=True)
class MoveResult:
    """Result of applying a directional move, before a random tile is spawned."""

    grid: Grid
    score_delta: int
    changed: bool


@dataclass(frozen=True, slots=True)
class GameState:
    """A complete observable game state."""

    grid: Grid
    score: int = 0

    def __post_init__(self) -> None:
        if len(self.grid) != BOARD_SIZE or any(len(row) != BOARD_SIZE for row in self.grid):
            raise ValueError("A 2048 board must be exactly 4x4.")
        if any(value < 0 or (value and value & (value - 1)) for row in self.grid for value in row):
            raise ValueError("Tiles must be zero or positive powers of two.")
        if self.score < 0:
            raise ValueError("Score cannot be negative.")

    @property
    def empty_count(self) -> int:
        return sum(value == 0 for row in self.grid for value in row)

    @property
    def max_tile(self) -> int:
        return max(max(row) for row in self.grid)

    @property
    def won(self) -> bool:
        return self.max_tile >= TARGET_TILE

    @property
    def terminal(self) -> bool:
        return not legal_moves(self)


def from_rows(rows: list[list[int]], score: int = 0) -> GameState:
    """Convenience constructor used by tests and integrations."""
    return GameState(tuple(tuple(row) for row in rows), score)


def _merge_line(line: tuple[int, ...]) -> tuple[tuple[int, ...], int]:
    compact = [tile for tile in line if tile]
    merged: list[int] = []
    score_delta = 0
    index = 0

    while index < len(compact):
        if index + 1 < len(compact) and compact[index] == compact[index + 1]:
            tile = compact[index] * 2
            merged.append(tile)
            score_delta += tile
            index += 2
        else:
            merged.append(compact[index])
            index += 1

    merged.extend([0] * (BOARD_SIZE - len(merged)))
    return tuple(merged), score_delta


def apply_direction(state: GameState, direction: Direction) -> MoveResult:
    """Slide and merge tiles. Random tile spawning is deliberately separate."""
    source = state.grid
    output = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
    score_delta = 0

    if direction in (Direction.LEFT, Direction.RIGHT):
        for row_index, row in enumerate(source):
            line = row if direction is Direction.LEFT else tuple(reversed(row))
            merged, gained = _merge_line(line)
            if direction is Direction.RIGHT:
                merged = tuple(reversed(merged))
            output[row_index] = list(merged)
            score_delta += gained
    else:
        for column in range(BOARD_SIZE):
            line = tuple(source[row][column] for row in range(BOARD_SIZE))
            if direction is Direction.DOWN:
                line = tuple(reversed(line))
            merged, gained = _merge_line(line)
            if direction is Direction.DOWN:
                merged = tuple(reversed(merged))
            for row in range(BOARD_SIZE):
                output[row][column] = merged[row]
            score_delta += gained

    grid = tuple(tuple(row) for row in output)
    return MoveResult(grid=grid, score_delta=score_delta, changed=grid != source)


def legal_moves(state: GameState) -> list[Direction]:
    """Return all actions that change the current board."""
    return [
        direction
        for direction in Direction
        if apply_direction(state, direction).changed
    ]


def with_spawn(state: GameState, row: int, column: int, value: int) -> GameState:
    """Return a state with a specified tile spawn; useful for deterministic tests."""
    if value not in (2, 4):
        raise ValueError("A spawned tile must be either 2 or 4.")
    if not (0 <= row < BOARD_SIZE and 0 <= column < BOARD_SIZE):
        raise IndexError("Spawn coordinates are outside the board.")
    if state.grid[row][column] != 0:
        raise ValueError("Cannot spawn a tile in an occupied cell.")
    grid = [list(line) for line in state.grid]
    grid[row][column] = value
    return GameState(tuple(tuple(line) for line in grid), state.score)
