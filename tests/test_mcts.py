from montecarlo_2048.ai.mcts import MCTSAgent, SearchConfig
from montecarlo_2048.domain.model import from_rows


def test_agent_returns_a_legal_action():
    state = from_rows([
        [2, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
        [0, 0, 0, 0],
    ])
    action = MCTSAgent(SearchConfig(simulations=25, rollout_depth=10), seed=42).choose_action(state)
    assert action is not None
    assert action.value in {"up", "down", "left", "right"}


def test_agent_returns_none_for_terminal_board():
    state = from_rows([
        [2, 4, 8, 16],
        [4, 8, 16, 32],
        [8, 16, 32, 64],
        [16, 32, 64, 128],
    ])
    assert MCTSAgent(SearchConfig(simulations=5), seed=1).choose_action(state) is None
