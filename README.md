<div align="center">

# 2048 · Monte Carlo Tree Search

### Stochastic Optimization through Simulation-Based Decision Making

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
![Algorithm](https://img.shields.io/badge/Algorithm-MCTS%20%2B%20UCT-334780)
![Interface](https://img.shields.io/badge/Interface-Tkinter-64748B)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

**Université Paris Dauphine – PSL** · Master 2 Artificial Intelligence & Data Science  
Monte Carlo Methods · Academic Year 2026–2027

[Overview](#overview) · [Methodology](#methodology) · [Benchmark](#experimental-benchmark) · [Quick Start](#quick-start)

</div>

---

## Overview

How can an intelligent agent make effective decisions when future outcomes are uncertain and no training dataset is available?

This project explores that question through **2048**, a stochastic sequential optimization problem. We implement a Monte Carlo Tree Search (MCTS) agent that evaluates possible actions by simulating future trajectories, balancing exploration and exploitation through Upper Confidence bounds applied to Trees (UCT).

Rather than learning from a pre-existing dataset, the agent generates experience directly from the game environment. The project combines a complete game engine, heuristic-guided search, an interactive desktop application, and a reproducible experimental pipeline.

## The optimization problem

The objective is to maximize the expected cumulative merge score while preserving opportunities for future moves and attempting to reach the 2048 tile.

| Component | Definition |
|---|---|
| State | A 4 × 4 board and its accumulated score |
| Actions | Up, down, left, right (legal moves only) |
| Transition | Deterministic slide and merge, followed by a stochastic tile spawn |
| Spawn distribution | Tile 2 with probability 0.9; tile 4 with probability 0.1 |
| Game reward | Sum of the values of newly merged tiles |
| Terminal condition | No legal moves remain |
| Success criterion | Reaching a tile of at least 2048 |

The game objective can be expressed as:

$$
\max_{\pi}\;\mathbb{E}_{\pi}\left[\sum_{t=0}^{T-1}r_t\right]
$$

The implemented agent approximates good decisions using finite-budget search and a heuristic rollout reward, rather than solving this objective exactly.

## Methodology

```mermaid
flowchart LR
    A[Current board] --> B[Selection · UCT]
    B --> C[Expansion]
    C --> D[Stochastic rollout]
    D --> E[Reward evaluation]
    E --> F[Backpropagation]
    F -->|Next simulation| B
    F -->|Budget exhausted| G[Choose action]
    G --> H[Execute move and spawn tile]
    H --> A
```

### Monte Carlo Tree Search

Each decision is supported by a configurable number of simulations. Selection uses the UCT criterion:

$$
\operatorname{UCT}(i)=\frac{W_i}{N_i}+C\sqrt{\frac{\ln N_p}{N_i}}
$$

The first term favors actions with high estimated rewards; the second encourages exploration of less-visited actions. Expansion, rollout and backpropagation progressively refine these estimates.

### Open-loop search under uncertainty

The search tree represents **action sequences rather than fixed board outcomes**. Random tile spawns are resampled during traversal, allowing the same sequence of actions to produce different future positions. This avoids treating stochastic transitions as deterministic.

### Heuristic-guided simulation

Rollouts combine greedy heuristic decisions with occasional random legal moves. The board evaluation function uses four complementary signals:

| Signal | Purpose | Weight |
|---|---|---:|
| Empty cells | Preserve mobility | 2.8 |
| Smoothness | Encourage compatible neighboring tiles | 0.18 |
| Largest tile in a corner | Encourage stable board organization | 2.0 |
| Logarithm of maximum tile | Reward tile progression | 0.03 |

The final rollout reward also incorporates a small logarithmic contribution from the score gained during the rollout. This is a handcrafted evaluation function, not a trained neural network.

## Experimental benchmark

**Configuration:** 300 simulations per move · Seeds 2026–2031 · 6 completed games out of 20 planned.

<div align="center">

| Mean score | Best score | Largest tile | Mean runtime |
|:---:|:---:|:---:|:---:|
| **4,394.67** | **6,024** | **512** | **23.19 min** |

</div>

| Seed | Final score | Maximum tile | Runtime (s) |
|---:|---:|---:|---:|
| 2026 | 4,672 | 512 | 1,356.04 |
| 2027 | 5,468 | 512 | 1,910.94 |
| 2028 | 2,788 | 256 | 1,177.42 |
| 2029 | 4,412 | 512 | 1,290.75 |
| 2030 | 3,004 | 256 | 1,022.63 |
| 2031 | 6,024 | 512 | 1,589.36 |

```text
Final score by seed
2026  ████████████████      4,672
2027  ██████████████████    5,468
2028  █████████             2,788
2029  ███████████████       4,412
2030  ██████████            3,004
2031  ████████████████████  6,024
```

Four games reached tile 512; none reached 2048. The experiment was stopped early due to computational cost. These results are preliminary and do not establish superiority over other search methods or simulation budgets.

Raw observations: [benchmark CSV](results/experiments/uct_300_seed2026_partial.csv) · [Evaluation methodology](docs/evaluation.md)

## Quick start

**Requirements:** Python 3.10+ and Tkinter. No third-party runtime dependencies are required.

From the project root:

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate
```

Install and launch:

```bash
python -m pip install -e .
python -m montecarlo_2048
```

### Interactive application

| Control | Action |
|---|---|
| Arrow keys / WASD | Play manually |
| New game | Reset the board |
| AI: one move | Request one MCTS decision |
| AI: autoplay | Let the agent play autonomously |
| Stop autoplay | Interrupt autonomous play |
| Simulation count | Adjust the search budget |

## Reproduce the experiments

Run a small experiment first to assess computational cost:

```bash
2048-evaluate --games 1 --simulations 50 --seed 2026 --output results/smoke.csv
```

Run the originally planned benchmark:

```bash
2048-evaluate --games 20 --simulations 300 --seed 2026 --output results/uct_300.csv
```

The evaluation runner records seeds, simulation budgets, final scores, maximum tiles, turns, success indicators and elapsed times. The existing partial CSV contains only the measurements collected during the interrupted experiment.

## Project architecture

```text
.
├── src/montecarlo_2048/
│   ├── domain/
│   │   ├── model.py          # Board representation and merge rules
│   │   └── engine.py         # Stochastic environment transitions
│   ├── ai/
│   │   ├── mcts.py           # Open-loop MCTS and UCT
│   │   └── heuristics.py     # Board evaluation
│   ├── evaluation/
│   │   └── runner.py         # Seeded experiments and CSV export
│   └── ui/
│       ├── app.py            # Interactive Tkinter application
│       └── theme.py          # Visual styling
├── tests/                   # Automated correctness tests
├── docs/                    # Technical and experimental documentation
├── results/experiments/     # Recorded benchmark observations
├── pyproject.toml           # Package configuration
└── README.md
```

The game engine is independent of the search algorithm and graphical interface, making the environment reusable for alternative decision-making methods.

## Testing

```bash
python -m pip install -e ".[dev]"
pytest
```

Tests cover tile merging, invalid moves, stochastic spawning and legal action selection.

## Research directions

- Compare simulation budgets using identical random seeds.
- Introduce random and greedy baselines to quantify the benefit of tree search.
- Investigate heuristic weights and rollout depth through ablation studies.
- Reduce search latency through profiling and more efficient board operations.
- Expand the benchmark to obtain more reliable estimates of score and success rate.

## Documentation

| Document | Content |
|---|---|
| [Architecture](docs/architecture.md) | Software design and module responsibilities |
| [Monte Carlo method](docs/monte_carlo_method.md) | Search algorithm and simulation strategy |
| [Experimental evaluation](docs/evaluation.md) | Benchmark protocol, results and limitations |

## References

- Kocsis, L., & Szepesvári, C. (2006). *Bandit Based Monte-Carlo Planning*. ECML.
- Browne, C. B., et al. (2012). *A Survey of Monte Carlo Tree Search Methods*. IEEE Transactions on Computational Intelligence and AI in Games, 4(1), 1–43.

## Authors

**Wifek Chabir · Cyrine Fakhfakh · Soumaya Romdhani**

Academic supervisor: **Prof. Tristan Cazenave**  
Université Paris Dauphine – PSL

## License

Distributed under the [MIT License](LICENSE).

---

<div align="center">
<sub>Monte Carlo Methods · From stochastic simulation to intelligent decision making.</sub>
</div>
