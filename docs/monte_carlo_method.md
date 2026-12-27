# Monte Carlo method used in the project

## Problem formulation

2048 is a single-player, stochastic, sequential decision problem.

- **State:** a 4 × 4 grid and the accumulated score.
- **Action:** one of four slide directions.
- **Transition:** tiles slide and merge deterministically; after a valid move,
  a new tile appears in a uniformly selected empty cell. Its value is 2 with
  probability 0.9 and 4 with probability 0.1.
- **Terminal condition:** no direction changes the board.
- **Objective:** maximize long-term board quality and score, with reaching 2048
  as a milestone.

## Monte Carlo Tree Search

The agent performs a fixed number of simulations for each decision. Each
iteration consists of the following phases.

1. **Selection:** traverse already expanded action edges. At each node, select
   the available action with the highest UCT value.
2. **Expansion:** add an action not yet represented at the current node.
3. **Simulation (rollout):** continue from the sampled state using a
   heuristic-guided policy with occasional random actions.
4. **Backpropagation:** add the rollout reward to the visit count and value sum
   of every node on the selected path.

The UCT selection score is:

\[
UCT_i = \bar{X}_i + C \sqrt{\frac{\ln N_p}{N_i}}
\]

where \(\bar{X}_i\) is the mean reward for action node \(i\), \(N_i\) is its
visit count, \(N_p\) is the parent visit count, and \(C\) is the exploration
constant.

## Stochastic transitions and open-loop tree

Tile spawning makes the environment stochastic. The implementation therefore
uses an **open-loop action tree**: tree edges represent action choices rather
than storing a single sampled successor state. When an action edge is traversed,
the game engine samples the spawn again. The same action sequence can therefore
lead to different sampled states across simulations.

This is an important modeling choice. A conventional deterministic tree that
stores one successor board per action would incorrectly treat one random spawn
sample as the only possible outcome of that action.

## Rollout policy and reward

Rollouts use a simple epsilon-style mixture:

- with configurable probability, choose an action whose immediate successor
  has the best heuristic value;
- otherwise, choose a legal action uniformly at random.

The heuristic combines:

- number of empty cells (more empty cells are preferred);
- smoothness (penalizes large differences between adjacent non-empty tiles);
- a corner bonus when the largest tile occupies a corner;
- a small logarithmic term based on the largest tile.

The rollout reward adds a small logarithmic score-gain component. This heuristic
is a design choice for this project; it is not part of the formal UCT equation.

## Parameters to study

| Parameter | Meaning | Suggested values |
|---|---|---|
| Simulations | MCTS iterations per move | 100, 300, 700, 1500 |
| Exploration constant | Exploration/exploitation balance | 0.7, 1.0, 1.35, 1.8 |
| Rollout depth | Maximum plies per rollout | 40, 80, 120 |
| Greedy rollout probability | Probability of heuristic action selection | 0.5, 0.78, 1.0 |

## Experimental methodology

For each parameter configuration:

1. Run multiple complete games with different, recorded random seeds.
2. Keep the number of games and stopping rules consistent.
3. Record final score, maximum tile, number of moves, and runtime.
4. Report mean and standard deviation, not only the best run.
5. Compare configurations under the same seed set where practical.

The included runner currently exports per-game observations to CSV. Statistical
summaries and plots can be produced from those records for the final report.
