# Architecture

The project follows a layered, package-based structure. The graphical interface
depends on the domain and AI layers; the domain layer does not depend on the UI.

```text
                 ┌─────────────────────────┐
                 │       UI (Tkinter)      │
                 │  app.py / theme.py      │
                 └────────────┬────────────┘
                              │
             ┌────────────────┴────────────────┐
             ▼                                 ▼
   ┌─────────────────────┐          ┌─────────────────────┐
   │   Domain / Engine   │          │     AI / MCTS       │
   │ model.py            │◄─────────│ mcts.py             │
   │ engine.py           │          │ heuristics.py       │
   └─────────────────────┘          └─────────────────────┘
                                             ▲
                                             │
                                  ┌──────────┴──────────┐
                                  │ Evaluation / Runner │
                                  └─────────────────────┘
```

## Responsibilities

- **Domain model:** immutable game state, directional actions, legal-move detection,
  and deterministic slide/merge rules.
- **Game engine:** stochastic environment dynamics, including random tile spawning.
- **AI:** MCTS/UCT selection, expansion, rollout, and reward backpropagation.
- **UI:** input handling and rendering only; it does not implement game rules.
- **Evaluation:** repeatable batch games and CSV result export.
- **Tests:** unit-level verification of rules, transitions, and agent legality.

## Why immutable states?

`GameState` is a frozen dataclass containing tuples. Search simulations cannot
accidentally mutate the live game board, and state snapshots are safe to pass
between the engine and search code.
