# 2048 with Monte Carlo Tree Search

**Monte Carlo Methods — Final Course Project**

A Python implementation of the 2048 puzzle and a computer agent based on
**Monte Carlo Tree Search (MCTS)** with the **Upper Confidence bounds applied
to Trees (UCT)** selection policy.

The project is designed to make the algorithm inspectable and experimentally
evaluatable: game rules, stochastic transitions, search logic, interface, and
batch evaluation are separated into independent modules.

## Project objectives

- Model 2048 as a stochastic, single-agent decision problem.
- Implement MCTS with UCT action selection.
- Handle random tile spawns correctly during simulations.
- Provide a playable desktop interface for human-vs-game and AI-assisted play.
- Evaluate the agent under configurable simulation budgets and random seeds.

## Features

- Standard 4 × 4 2048 rules, including single-merge-per-move behavior.
- Immutable game-state representation.
- Random tile spawning: 2 with probability 90%, 4 with probability 10%.
- MCTS agent with selection, expansion, rollout, and backpropagation.
- Heuristic-guided rollouts with occasional random exploration.
- Tkinter graphical interface with keyboard controls.
- AI single-step and autoplay modes.
- Batch evaluation with CSV output.
- Unit tests for game rules, environment transitions, and AI action legality.

## Requirements

- Python 3.10 or newer.
- Tkinter, usually included with standard Python distributions.
- No runtime third-party dependencies.

For development and testing, install the optional tools:

```bash
python -m pip install -e ".[dev]"
```

## Quick start

Clone or extract the project, then from its root directory:

```bash
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the package in editable mode and launch the game:

```bash
python -m pip install -e .
python -m montecarlo_2048
```

Alternatively, after installation:

```bash
2048-mcts
```

## How to play

- Use the arrow keys or `W`, `A`, `S`, `D` to move the tiles.
- **New game** starts a fresh board.
- **AI: one move** asks the MCTS agent to choose one action.
- **AI: autoplay** lets the agent play until the game ends; press **Stop autoplay**
  to interrupt it.
- The simulation count controls the number of MCTS iterations per AI decision.
  More simulations generally require more computation time.

## Repository structure

```text
montecarlo-2048/
├── pyproject.toml
├── README.md
├── LICENSE
├── .gitignore
├── docs/
│   ├── architecture.md
│   └── monte_carlo_method.md
├── src/
│   └── montecarlo_2048/
│       ├── __init__.py
│       ├── __main__.py
│       ├── domain/
│       │   ├── __init__.py
│       │   ├── model.py
│       │   └── engine.py
│       ├── ai/
│       │   ├── __init__.py
│       │   ├── heuristics.py
│       │   └── mcts.py
│       ├── evaluation/
│       │   ├── __init__.py
│       │   └── runner.py
│       └── ui/
│           ├── __init__.py
│           ├── app.py
│           └── theme.py
└── tests/
    ├── test_game_rules.py
    ├── test_engine.py
    └── test_mcts.py
```

See [`docs/architecture.md`](docs/architecture.md) for module responsibilities
and [`docs/monte_carlo_method.md`](docs/monte_carlo_method.md) for the algorithm
and experimental design.

## Monte Carlo Tree Search

At each AI decision, the agent runs a configurable number of simulations.
Each simulation follows four phases:

1. **Selection:** traverse the current search tree using UCT.
2. **Expansion:** add an action that has not yet been expanded at the selected node.
3. **Simulation:** perform a rollout from the sampled state using the rollout policy.
4. **Backpropagation:** update visit counts and accumulated rewards along the path.

The UCT score for a candidate action \(i\) is:

\[
UCT_i = \frac{W_i}{N_i} + C\sqrt{\frac{\ln N_p}{N_i}}
\]

where \(W_i\) is the accumulated reward, \(N_i\) is the number of visits to
action node \(i\), \(N_p\) is the parent visit count, and \(C\) is the
exploration constant.

### Stochasticity in 2048

A successful slide is followed by a random tile spawn. The search uses an
**open-loop action tree**: nodes represent action sequences, and stochastic
tile spawns are sampled again whenever an edge is traversed. This allows the
same action sequence to produce different states across simulations instead
of incorrectly storing one random outcome as deterministic.

### Rollout evaluation

The rollout policy usually chooses a move with a strong immediate heuristic
score, but sometimes chooses a random legal move to preserve exploration.
The heuristic considers empty cells, adjacent-tile smoothness, largest-tile
corner placement, and a small logarithmic tile term. The final rollout reward
also includes a small contribution from score gained during the rollout.

This heuristic is an engineering choice for the project. It is not a learned
policy and does not guarantee optimal play.

## Running experiments

The evaluation runner plays multiple AI games and writes one record per game
to a CSV file:

```bash
2048-evaluate --games 20 --simulations 300 --seed 2026 --output results/uct_300.csv
```

Or run it as a module:

```bash
python -m montecarlo_2048.evaluation.runner \
  --games 20 \
  --simulations 300 \
  --seed 2026 \
  --output results/uct_300.csv
```

The CSV contains:

| Column | Description |
|---|---|
| `seed` | Random seed used for the game |
| `simulations` | MCTS iterations per decision |
| `score` | Final game score |
| `max_tile` | Largest tile achieved |
| `turns` | Number of successful moves |
| `won` | 1 if the 2048 tile was reached, otherwise 0 |
| `elapsed_seconds` | Total elapsed game time |

For a course report, compare several simulation budgets (for example 100, 300,
700, and 1500) over the same set of seeds. Report mean and standard deviation
for score, maximum tile, and runtime. Do not draw conclusions from a single
game or only the best run.

## Tests

Run the automated test suite from the repository root:

```bash
python -m pip install -e ".[dev]"
pytest
```

The tests cover core merge rules, no-op behavior, tile spawning, and the
agent's legal-action behavior.

## Limitations and possible extensions

- The rollout policy uses a manually designed heuristic.
- Search quality and decision latency depend on the simulation budget.
- The current search is open-loop and does not maintain explicit chance nodes.
- The current evaluation runner reports per-game records; statistical analysis
  and visualization can be added as a separate experiment notebook or script.

Possible extensions include explicit chance nodes, RAVE/GRAVE-inspired
statistics, adaptive rollout policies, parameter sweeps, and confidence
intervals for experimental comparisons.

## Academic note

The implementation is an educational course project. In the final submission,
include your team members, course/instructor details, experiment results,
hardware/software environment, and any references required by your course.
The reported experimental results should come from runs performed by your team;
no performance claims are hard-coded in this repository.
