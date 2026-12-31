<div align="center">

<img src="assets/banner.png" alt="2048 / MCTS — Simulation-based intelligence" width="100%" />

**An autonomous 2048 agent powered by stochastic planning, not training data.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/) ![Search](https://img.shields.io/badge/Search-Open--loop%20MCTS-0891b2?style=flat-square) ![Policy](https://img.shields.io/badge/Selection-UCT-334155?style=flat-square) [![License](https://img.shields.io/badge/License-MIT-64748b?style=flat-square)](LICENSE)

[**Quickstart**](#quickstart) · [**How it works**](#how-it-works) · [**Benchmark**](#benchmark) · [**Architecture**](#architecture)

</div>

## See the agent in action

<div align="center">
<img src="assets/agent-replay.gif" alt="Actual 24-move MCTS agent replay" width="720" />
<br/><sub>Recorded from the project engine and agent · seed 42 · 12 simulations per move · rollout depth 12. Short illustrative run, separate from the benchmark.</sub>
</div>

2048 is easy to play and difficult to optimize. Every move changes the board, and every new tile introduces uncertainty. This project tackles that challenge with **Monte Carlo Tree Search (MCTS)**, generating possible futures directly from the game simulator and using their outcomes to guide decisions.

| Play | Plan | Experiment |
| :--- | :--- | :--- |
| Desktop game with manual and autonomous modes | Open-loop search, UCT and heuristic-guided rollouts | Seeded experiments, configurable budgets and CSV exports |

## Quickstart

Requires Python 3.10+ and Tkinter (install your operating system's Tkinter package if missing).

```bash
python -m pip install -e .
python -m montecarlo_2048
```

<details>
<summary><b>Explore the controls</b></summary>

| Control | Behavior |
|---|---|
| Arrow keys / WASD | Manual play |
| AI: one move | Ask the agent for a decision |
| AI: autoplay | Run autonomous play |
| Stop autoplay | Interrupt autonomous play |
| Simulations | Adjust search effort |
| New game | Reset the board |

</details>

## How it works

```mermaid
flowchart LR
    A[Board] --> B[UCT selection]
    B --> C[Expand action]
    C --> D[Sample tile spawn]
    D --> E[Heuristic rollout]
    E --> F[Backpropagate reward]
    F -->|Budget remaining| B
    F -->|Budget exhausted| G[Most visited action]
    G --> H[Execute move]
    H --> A
```

Unlike a deterministic game tree, an **open-loop tree** stores action sequences. Each traversal resamples random tile spawns, allowing the same action to be evaluated across different possible outcomes.

<details>
<summary><b>01 / Optimization model</b></summary>

The objective is to maximize expected cumulative merge rewards over legal actions. The agent approximates this objective using a finite simulation budget and a handcrafted rollout evaluation.

$$\max_\pi\;\mathbb{E}_\pi\left[\sum_{t=0}^{T-1}r_t\right]$$

- State: 4 × 4 board and accumulated score.
- Actions: legal slides in four directions.
- Transition: deterministic merge followed by a random tile spawn (2 with probability 90%, 4 with probability 10%).
- Terminal state: no legal moves remain.

</details>

<details>
<summary><b>02 / Exploration versus exploitation</b></summary>

UCT balances estimated action value and uncertainty:

$$\mathrm{UCT}(i)=\frac{W_i}{N_i}+C\sqrt{\frac{\ln N_p}{N_i}}$$

The final action is selected by visit count, with mean value used to break ties.

</details>

<details>
<summary><b>03 / Search configuration and reward</b></summary>

| Parameter | Default SearchConfig |
|---|---:|
| Simulations | 700 |
| Exploration constant | 1.35 |
| Rollout depth | 80 |
| Greedy rollout probability | 0.78 |

The heuristic combines empty cells, board smoothness, corner placement of the maximum tile and tile progression. Rollout rewards also account for score gains. No neural network or offline training dataset is required.

[Read the full method](docs/monte_carlo_method.md)

</details>

## Benchmark

<div align="center">

| Mean score | Best score | Largest tile | Games completed |
|:---:|:---:|:---:|:---:|
| **4,394.67** | **6,024** | **512** | **6 / 20** |

<img src="assets/benchmark.png" alt="Final scores for six benchmark seeds" width="100%" />

</div>

**300 simulations per decision.** Preliminary results from six completed games; none reached 2048. Mean runtime was approximately 23.19 minutes per game. The planned benchmark was incomplete, so these results do not establish superiority over other agents.

<details>
<summary><b>Inspect raw observations</b></summary>

| Seed | Score | Max tile | Runtime (s) |
|---:|---:|---:|---:|
| 2026 | 4672 | 512 | 1356.04 |
| 2027 | 5468 | 512 | 1910.94 |
| 2028 | 2788 | 256 | 1177.42 |
| 2029 | 4412 | 512 | 1290.75 |
| 2030 | 3004 | 256 | 1022.63 |
| 2031 | 6024 | 512 | 1589.36 |

[Source CSV](results/experiments/uct_300_seed2026_partial.csv) · [Evaluation protocol](docs/evaluation.md)

</details>

<details>
<summary><b>Run your own experiment</b></summary>

```bash
# Start with a small computational budget
2048-evaluate --games 1 --simulations 50 --seed 2026 --output results/smoke.csv

# Full planned benchmark (computationally expensive)
2048-evaluate --games 20 --simulations 300 --seed 2026 --output results/uct_300.csv
```

</details>

## Architecture

```mermaid
flowchart TD
    UI[Desktop UI / Tkinter] --> Engine[Game engine]
    UI --> Agent[MCTS agent]
    Runner[Evaluation runner] --> Agent
    Runner --> Engine
    Agent --> Engine
    Agent --> H[Heuristic evaluation]
    Engine --> Model[Board model and game rules]
    H --> Model
    Runner --> CSV[(CSV results)]
```

| Module | Responsibility |
|---|---|
| [`domain/`](src/montecarlo_2048/domain/) | Game rules, state and stochastic transitions |
| [`ai/`](src/montecarlo_2048/ai/) | Open-loop MCTS and heuristic scoring |
| [`ui/`](src/montecarlo_2048/ui/) | Interactive desktop application |
| [`evaluation/`](src/montecarlo_2048/evaluation/) | Seeded experimental runner |
| [`tests/`](tests/) | Game mechanics and search tests |

<details>
<summary><b>Development and tests</b></summary>

```bash
python -m pip install -e ".[dev]"
python -m pytest
```

</details>

## Further reading

[Architecture notes](docs/architecture.md) · [Monte Carlo methodology](docs/monte_carlo_method.md) · [Evaluation protocol](docs/evaluation.md)

## Contributors

Wifek Chabir · Cyrine Fakhfakh · Soumaya Romdhani

Released under the [MIT License](LICENSE).
