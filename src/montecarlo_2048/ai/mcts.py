"""Open-loop Monte Carlo Tree Search with UCT action selection.

2048 is stochastic: after a slide, a random 2 or 4 tile appears. This
implementation uses an open-loop action tree. A tree edge stores an action,
not a single sampled successor board; each visit re-samples the stochastic
tile spawn. This avoids treating one sampled chance outcome as the only
possible successor of an action.
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field

from montecarlo_2048.ai.heuristics import evaluate_state
from montecarlo_2048.domain.engine import GameEngine
from montecarlo_2048.domain.model import Direction, GameState, apply_direction, legal_moves


@dataclass(slots=True)
class SearchNode:
    """Statistics for an action-sequence node in the open-loop tree."""

    parent: SearchNode | None = None
    action: Direction | None = None
    visits: int = 0
    value_sum: float = 0.0
    children: dict[Direction, SearchNode] = field(default_factory=dict)

    @property
    def mean_value(self) -> float:
        return self.value_sum / self.visits if self.visits else 0.0


@dataclass(frozen=True, slots=True)
class SearchConfig:
    simulations: int = 700
    exploration_constant: float = 1.35
    rollout_depth: int = 80
    greedy_rollout_probability: float = 0.78

    def __post_init__(self) -> None:
        if self.simulations < 1:
            raise ValueError("simulations must be at least 1")
        if self.exploration_constant < 0:
            raise ValueError("exploration_constant cannot be negative")
        if self.rollout_depth < 1:
            raise ValueError("rollout_depth must be at least 1")
        if not 0.0 <= self.greedy_rollout_probability <= 1.0:
            raise ValueError("greedy_rollout_probability must be between 0 and 1")


class MCTSAgent:
    """Choose 2048 actions using Monte Carlo Tree Search (UCT)."""

    def __init__(
        self,
        config: SearchConfig | None = None,
        seed: int | None = None,
    ) -> None:
        self.config = config or SearchConfig()
        self.rng = random.Random(seed)

    def choose_action(self, state: GameState) -> Direction | None:
        actions = legal_moves(state)
        if not actions:
            return None

        root = SearchNode()
        for _ in range(self.config.simulations):
            self._run_iteration(root, state)

        # Robust-child policy: choose the most visited root action.
        return max(
            root.children.values(),
            key=lambda child: (child.visits, child.mean_value),
        ).action

    def _run_iteration(self, root: SearchNode, initial_state: GameState) -> None:
        node = root
        state = initial_state
        path = [root]
        engine = GameEngine(self.rng)

        # Selection / expansion. The current sampled state determines which
        # actions are legal at this point in the open-loop trajectory.
        while True:
            actions = legal_moves(state)
            if not actions:
                break

            unexpanded = [action for action in actions if action not in node.children]
            if unexpanded:
                action = self.rng.choice(unexpanded)
                child = SearchNode(parent=node, action=action)
                node.children[action] = child
                moved = apply_direction(state, action)
                state = engine.spawn_tile(GameState(moved.grid, state.score + moved.score_delta))
                node = child
                path.append(node)
                break

            eligible = [node.children[action] for action in actions]
            log_parent = math.log(max(1, node.visits))
            node = max(
                eligible,
                key=lambda child: child.mean_value
                + self.config.exploration_constant
                * math.sqrt(log_parent / max(1, child.visits)),
            )
            moved = apply_direction(state, node.action)
            state = engine.spawn_tile(GameState(moved.grid, state.score + moved.score_delta))
            path.append(node)

        reward = self._rollout(state, engine)
        for visited in path:
            visited.visits += 1
            visited.value_sum += reward

    def _rollout(self, state: GameState, engine: GameEngine) -> float:
        current = state
        for _ in range(self.config.rollout_depth):
            actions = legal_moves(current)
            if not actions:
                break

            if self.rng.random() < self.config.greedy_rollout_probability:
                scored_actions: list[tuple[float, Direction]] = []
                for action in actions:
                    moved = apply_direction(current, action)
                    successor = GameState(
                        moved.grid,
                        current.score + moved.score_delta,
                    )
                    scored_actions.append(
                        (evaluate_state(successor) + 0.0005 * moved.score_delta, action)
                    )
                best_value = max(value for value, _ in scored_actions)
                best_actions = [
                    action
                    for value, action in scored_actions
                    if math.isclose(value, best_value, abs_tol=1e-12)
                ]
                action = self.rng.choice(best_actions)
            else:
                action = self.rng.choice(actions)

            current, _, _ = engine.step(current, action)

        return evaluate_state(current) + 0.002 * math.log1p(current.score - state.score)
