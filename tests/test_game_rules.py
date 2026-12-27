from montecarlo_2048.domain.model import (
    Direction, apply_direction, from_rows, legal_moves,
)


def test_left_merge_combines_each_tile_once():
    state = from_rows([
        [2, 2, 2, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ])
    result = apply_direction(state, Direction.LEFT)
    assert result.grid[0] == (4, 4, 0, 0)
    assert result.score_delta == 8
    assert result.changed


def test_right_move():
    state = from_rows([
        [2, 0, 0, 2],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ])
    result = apply_direction(state, Direction.RIGHT)
    assert result.grid[0] == (0, 0, 0, 4)


def test_vertical_merge():
    state = from_rows([
        [2, 0, 0, 0],
        [2, 0, 0, 0],
        [2, 0, 0, 0],
        [2, 0, 0, 0],
    ])
    result = apply_direction(state, Direction.UP)
    assert tuple(row[0] for row in result.grid) == (4, 4, 0, 0)


def test_invalid_move_does_not_change_board():
    state = from_rows([
        [2, 4, 8, 16],
        [4, 8, 16, 32],
        [8, 16, 32, 64],
        [16, 32, 64, 128],
    ])
    result = apply_direction(state, Direction.LEFT)
    assert not result.changed
    assert result.grid == state.grid
    assert legal_moves(state) == []
