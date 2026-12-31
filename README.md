<div align="center">

<img src="assets/banner.svg" alt="2048 / MCTS — Planning under uncertainty" width="100%" />

**An autonomous decision-making agent that learns about possible futures through simulation.**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/) ![Open-loop MCTS](https://img.shields.io/badge/Search-Open--loop%20MCTS-0891b2?style=flat-square) ![UCT](https://img.shields.io/badge/Policy-UCT-7c3aed?style=flat-square) [![MIT License](https://img.shields.io/badge/License-MIT-475569?style=flat-square)](LICENSE)

[**Demo**](#demo) · [**Quickstart**](#quickstart) · [**Decision engine**](#decision-engine) · [**Benchmark**](#benchmark) · [**Architecture**](#architecture)

</div>

## Demo

<div align="center">

<img src="assets/agent-replay.gif" alt="Animated replay recorded from the MCTS agent" width="760" />

<sub>Actual agent replay · seed 42 · 12 simulations per move · rollout depth 12. Illustrative run, independent of the benchmark.</sub>

</div>

2048 is a stochastic optimization problem: each slide is deterministic, but a new random tile changes the future decision space. This project uses **Monte Carlo Tree Search (MCTS)** to explore possible trajectories and select a promising move without an offline training dataset.

| Interactive application | Search engine | Experimental pipeline |
| :--- | :--- | :--- |
| Play manually or let the agent take over. | Open-loop MCTS, UCT and heuristic-guided rollouts. | Reproducible seeded games and CSV results. |

## Quickstart

**Python 3.10+** · Tkinter · No third-party runtime dependencies.

From the repository root:

```bash
python -m pip install -e .
python -m montecarlo_2048
```

<details>
<summary><b>Environment setup and controls</b></summary>

Create a virtual environment before installing if desired:

```bash
python -m venv .venv
```

Windows PowerShell: `.venv\Scripts\Activate.ps1`  
Linux/macOS: `source .venv/bin/activate`

If Tkinter is missing, install the package appropriate for your system.

| Control | Action |
|---|---|
| Arrow keys / WASD | Manual play |
| AI: one move | Request a search decision |
| AI: autoplay | Run the agent autonomously |
| Stop autoplay | Stop automatic play |
| Simulations | Adjust the search budget |
| New game | Reset the board |

</details>

## Decision engine

### Stochastic transitions

<img src="assets/stochastic-transition.svg" alt="A deterministic left move merges tiles for 16 points; the resulting board has 11 empty cells, generating 22 possible tile spawns." width="100%" />

A valid move is followed by a uniformly sampled empty cell and a new tile: **2 with probability 90%**, **4 with probability 10%**. Consequently, an open-loop tree stores action sequences rather than one fixed outcome per node.

<details>
<summary><b>Formal optimization model</b></summary>

The state comprises a 4 × 4 board and its accumulated score. The action set contains only directions that change the board. The game ends when no legal actions remain, while reaching tile 2048 is a success milestone.

A natural objective is expected cumulative merge reward:

$$
\max_{\pi}\;\mathbb{E}_{\pi}\left[\sum_{t=0}^{T-1}r_t\right]
$$

The implemented search approximates useful decisions through a handcrafted surrogate evaluation rather than solving the exact score objective.

</details>

### Simulation, selection and feedback

<img src="assets/mcts-cycle.svg" alt="MCTS cycle: selection, expansion, stochastic simulation and backpropagation; choose the most visited root action when the budget is exhausted." width="100%" />

Each search iteration evaluates one possible future. UCT balances empirical action quality with exploration of less-visited nodes.

$$
\operatorname{UCT}(i)=\frac{W_i}{N_i}+C\sqrt{\frac{\ln N_p}{N_i}}
$$

After the simulation budget is exhausted, the agent selects the root action with the greatest visit count, using mean value to break ties.

### Inside the root decision

<img src="assets/search-tree.svg" alt="Actual root statistics: DOWN 3 visits, LEFT 5, RIGHT 110, UP 2. RIGHT is selected after 120 simulations." width="100%" />

This is an instrumented decision on the displayed board, not mock data. The agent selected **RIGHT**, which received 110 of 120 root visits. The mean values are heuristic rollout rewards, not predicted game scores.

<details>
<summary><b>Reproduce this search trace</b></summary>

Run this snippet after installing the package. It uses the existing iteration method to expose the root statistics for inspection.

```python
from montecarlo_2048.ai.mcts import MCTSAgent, SearchConfig, SearchNode
from montecarlo_2048.domain.model import GameState

state = GameState((
    (2, 0, 4, 2),
    (4, 8, 2, 0),
    (0, 4, 8, 4),
    (0, 0, 2, 16),
))
agent = MCTSAgent(
    SearchConfig(simulations=120, rollout_depth=25), seed=17
)
root = SearchNode()

for _ in range(agent.config.simulations):
    agent._run_iteration(root, state)

for action, node in sorted(root.children.items(), key=lambda item: item[0].value):
    print(action.value, node.visits, round(node.mean_value, 2))
```

</details>

### Heuristic-guided reward

<img src="assets/reward.svg" alt="Worked heuristic example: empty cells +14, smoothness -3.24, corner occupancy +2, largest tile +0.12; total board heuristic 12.88." width="100%" />

Empty cells preserve mobility, neighboring tile smoothness penalizes abrupt log-value differences, and corner placement rewards organized boards. During a greedy rollout step, the heuristic is evaluated on the post-slide, pre-spawn board together with a small immediate merge-score bonus.

<details>
<summary><b>Search configuration and exact rollout reward</b></summary>

| Parameter | Default |
|---|---:|
| Simulations per decision | 700 |
| UCT exploration constant | 1.35 |
| Maximum rollout depth | 80 |
| Greedy rollout probability | 0.78 |

The remaining 22% of rollout moves are sampled uniformly from legal actions. These are the defaults of `SearchConfig`; the benchmark explicitly uses 300 simulations.

$$
R = H(s_{\mathrm{end}}) + 0.002\ln(1+q_{\mathrm{end}}-q_{\mathrm{start}})
$$

The score gain is measured from the beginning of the rollout, excluding moves made during tree selection and expansion. The reward is handcrafted, not a learned value function.

[Search implementation](src/montecarlo_2048/ai/mcts.py) · [Heuristic implementation](src/montecarlo_2048/ai/heuristics.py) · [Full method](docs/monte_carlo_method.md)

</details>

## Benchmark

<img src="assets/benchmark-dashboard.svg" alt="Benchmark dashboard: mean score 4,394.67, best 6,024, maximum tile 512, mean runtime 23.19 min. Scores and runtimes by seed, and completion status of 6 of 20 planned games." width="100%" />

The available benchmark contains six completed games with **300 simulations per decision**. The experiment was interrupted because of computational cost. Four games reached tile 512 and two reached 256; none reached 2048. These are preliminary measurements, not a claim of superiority or optimal play.

<details>
<summary><b>Inspect the original measurements</b></summary>

| Seed | Score | Maximum tile | Runtime (seconds) |
|---:|---:|---:|---:|
| 2026 | 4,672 | 512 | 1,356.04 |
| 2027 | 5,468 | 512 | 1,910.94 |
| 2028 | 2,788 | 256 | 1,177.42 |
| 2029 | 4,412 | 512 | 1,290.75 |
| 2030 | 3,004 | 256 | 1,022.63 |
| 2031 | 6,024 | 512 | 1,589.36 |

[Raw CSV](results/experiments/uct_300_seed2026_partial.csv) · [Evaluation methodology](docs/evaluation.md)

</details>

<details>
<summary><b>Run your own benchmark</b></summary>

Start with a small search budget:

```bash
2048-evaluate --games 1 --simulations 50 --seed 2026 --output results/smoke.csv
```

Reproduce the originally planned experiment (computationally expensive):

```bash
2048-evaluate --games 20 --simulations 300 --seed 2026 --output results/uct_300.csv
```

The runner exports a record per game with seed, simulation budget, score, maximum tile, turns, success indicator and elapsed time.

</details>

## Architecture

<img src="assets/architecture.svg" alt="Dependency diagram connecting the Tkinter UI and evaluation runner to the MCTS agent and shared domain engine, with a separate heuristic module." width="100%" />

| Module | Responsibility |
|---|---|
| [domain/](src/montecarlo_2048/domain/) | Immutable board state, game rules and stochastic transitions |
| [ai/](src/montecarlo_2048/ai/) | MCTS, UCT and heuristic evaluation |
| [ui/](src/montecarlo_2048/ui/) | Manual and autonomous desktop play |
| [evaluation/](src/montecarlo_2048/evaluation/) | Seeded experiments and CSV export |
| [tests/](tests/) | Game mechanics and action legality |

<details>
<summary><b>Development and correctness tests</b></summary>

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

</details>

### Next experiments

- [ ] Compare simulation budgets using the same set of seeds.
- [ ] Introduce random and greedy baselines.
- [ ] Study the effect of rollout depth and heuristic weights.
- [ ] Profile runtime and optimize repeated board computations.

## Contributors

Wifek Chabir · Cyrine Fakhfakh · Soumaya Romdhani

[Architecture notes](docs/architecture.md) · [Monte Carlo methodology](docs/monte_carlo_method.md) · [Evaluation protocol](docs/evaluation.md) · [MIT License](LICENSE)
