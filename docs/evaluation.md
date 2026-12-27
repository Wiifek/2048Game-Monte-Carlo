# Experimental Evaluation

## 1. Objective

This evaluation investigates the performance of the Monte Carlo Tree Search (MCTS) agent in the 2048 environment, with particular attention to decision quality and computational cost.

## 2. Experimental Configuration

| Parameter | Value |
|---|---|
| Algorithm | Monte Carlo Tree Search (MCTS) |
| Selection strategy | UCT |
| Simulations per move | 300 |
| Planned games | 20 |
| Completed games | 6 |
| Initial random seed | 2026 |
| Environment | 2048 |

## 3. Results

The experiment was interrupted after six completed games because of the computational cost.

| Game | Seed | Score | Maximum Tile | Execution Time (s) |
|---|---:|---:|---:|---:|
| 1 | 2026 | 4672 | 512 | 1356.04 |
| 2 | 2027 | 5468 | 512 | 1910.94 |
| 3 | 2028 | 2788 | 256 | 1177.42 |
| 4 | 2029 | 4412 | 512 | 1290.75 |
| 5 | 2030 | 3004 | 256 | 1022.63 |
| 6 | 2031 | 6024 | 512 | 1589.36 |

### Summary

- Average score: 4394.67
- Highest score: 6024
- Lowest score: 2788
- Average maximum tile: 426.67
- Games reaching 512: 4 out of 6
- Games reaching 2048: 0 out of 6
- Observed win rate: 0%
- Average execution time: 1391.19 seconds

## 4. Discussion

The agent achieved an average score of 4394.67, demonstrating its ability to perform multiple tile merges. However, none of the six games reached the target tile of 2048.

The experiment also revealed a significant computational cost. Each game required approximately 23 minutes, on average, with 300 simulations performed per move.

The variation in scores and maximum tiles illustrates the impact of stochastic tile spawning on the agent's performance.

These findings suggest that the current MCTS configuration provides a computationally expensive approach that requires further optimization and evaluation.

## 5. Limitations

The experiment was originally configured for 20 games but was stopped after six completed games because of its execution time.

Consequently, the results should be interpreted as preliminary observations rather than statistically conclusive performance measurements.

The number of turns per game was not included in the collected terminal output and remains to be analyzed.

## 6. Future Experiments

Future experiments should investigate smaller simulation budgets, such as 50 and 100 simulations per move, and compare them with the current 300-simulation configuration.

The comparison should use consistent random seeds and evaluate:

- Average score
- Maximum tile
- Win rate
- Average number of turns
- Average execution time

The objective is to identify a reasonable balance between playing performance and computational efficiency.