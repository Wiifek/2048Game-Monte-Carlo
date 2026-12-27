import random

from montecarlo_2048.domain.engine import GameEngine
from montecarlo_2048.domain.model import Direction, from_rows


def test_new_game_starts_with_two_tiles():
    state = GameEngine(random.Random(7)).new_game()
    assert sum(value != 0 for row in state.grid for value in row) == 2


def test_successful_move_spawns_exactly_one_tile():
    engine = GameEngine(random.Random(3))
    state = from_rows([
        [2, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ])
    next_state, gained, changed = engine.step(state, Direction.RIGHT)
    assert changed
    assert gained == 0
    assert sum(value != 0 for row in next_state.grid for value in row) == 2


def test_noop_does_not_spawn_tile():
    engine = GameEngine(random.Random(3))
    state = from_rows([
        [2, 4, 8, 16],
        [4, 8, 16, 32],
        [8, 16, 32, 64],
        [16, 32, 64, 128],
    ])
    next_state, gained, changed = engine.step(state, Direction.LEFT)
    assert not changed
    assert gained == 0
    assert next_state == state
