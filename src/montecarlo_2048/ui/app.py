"""Tkinter presentation layer. Game rules and AI remain outside the UI."""

from __future__ import annotations

import random
import tkinter as tk
from tkinter import messagebox, ttk

from montecarlo_2048.ai.mcts import MCTSAgent, SearchConfig
from montecarlo_2048.domain.engine import GameEngine
from montecarlo_2048.domain.model import Direction, GameState, legal_moves
from montecarlo_2048.ui.theme import (
    BACKGROUND,
    BOARD_BACKGROUND,
    EMPTY_TILE,
    TEXT_DARK,
    TEXT_LIGHT,
    TILE_COLORS,
)


class GameApplication:
    """Coordinates the UI with the domain engine and MCTS agent."""

    KEY_BINDINGS = {
        "Up": Direction.UP, "w": Direction.UP, "W": Direction.UP,
        "Down": Direction.DOWN, "s": Direction.DOWN, "S": Direction.DOWN,
        "Left": Direction.LEFT, "a": Direction.LEFT, "A": Direction.LEFT,
        "Right": Direction.RIGHT, "d": Direction.RIGHT, "D": Direction.RIGHT,
    }

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("2048 | Monte Carlo Tree Search")
        self.root.configure(bg=BACKGROUND)
        self.engine = GameEngine(random.Random())
        self.state = self.engine.new_game()
        self.best_score = 0
        self.busy = False
        self.autoplay_enabled = False
        self.win_message_shown = False
        self.tile_labels: list[list[tk.Label]] = []

        self._build_layout()
        self.root.bind("<Key>", self._on_key_press)
        self._render()

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, bg=BACKGROUND, padx=14, pady=12)
        header.pack(fill="x")
        tk.Label(
            header, text="2048", font=("Arial", 30, "bold"),
            bg=BACKGROUND, fg=TEXT_DARK,
        ).pack(side="left")

        score_panel = tk.Frame(header, bg=BACKGROUND)
        score_panel.pack(side="right")
        self.score_label = self._score_badge(score_panel, "SCORE  0")
        self.score_label.pack(side="left", padx=3)
        self.best_label = self._score_badge(score_panel, "BEST  0")
        self.best_label.pack(side="left", padx=3)

        controls = tk.Frame(self.root, bg=BACKGROUND, padx=14)
        controls.pack(fill="x", pady=(0, 10))
        ttk.Button(controls, text="New game", command=self.new_game).pack(side="left", padx=3)
        ttk.Button(controls, text="AI: one move", command=self.play_ai_move).pack(side="left", padx=3)
        self.autoplay_button = ttk.Button(
            controls, text="AI: autoplay", command=self.toggle_autoplay
        )
        self.autoplay_button.pack(side="left", padx=3)

        self.simulations = tk.IntVar(value=700)
        tk.Label(controls, text="Simulations:", bg=BACKGROUND, fg=TEXT_DARK).pack(
            side="left", padx=(12, 4)
        )
        tk.Spinbox(
            controls, from_=100, to=5000, increment=100,
            width=6, textvariable=self.simulations,
        ).pack(side="left")

        board_frame = tk.Frame(
            self.root, bg=BOARD_BACKGROUND, padx=7, pady=7
        )
        board_frame.pack(padx=14, pady=4)
        for row in range(4):
            label_row = []
            for column in range(4):
                label = tk.Label(
                    board_frame, text="", width=5, height=2,
                    font=("Arial", 23, "bold"), bg=EMPTY_TILE, fg=TEXT_DARK,
                )
                label.grid(row=row, column=column, padx=4, pady=4, ipadx=2, ipady=8)
                label_row.append(label)
            self.tile_labels.append(label_row)

        tk.Label(
            self.root,
            text="Arrow keys / WASD to move · MCTS agent uses UCT simulations",
            bg=BACKGROUND, fg=TEXT_DARK, font=("Arial", 10), pady=10,
        ).pack()

    @staticmethod
    def _score_badge(parent: tk.Widget, text: str) -> tk.Label:
        return tk.Label(
            parent, text=text, font=("Arial", 11, "bold"),
            bg=BOARD_BACKGROUND, fg=TEXT_LIGHT, padx=12, pady=8,
        )

    def _render(self) -> None:
        for row in range(4):
            for column in range(4):
                value = self.state.grid[row][column]
                self.tile_labels[row][column].configure(
                    text=str(value) if value else "",
                    bg=TILE_COLORS.get(value, "#3c3a32") if value else EMPTY_TILE,
                    fg=TEXT_DARK if value <= 4 else TEXT_LIGHT,
                    font=("Arial", 23 if value < 1000 else 18, "bold"),
                )
        self.score_label.configure(text=f"SCORE  {self.state.score}")
        self.best_label.configure(text=f"BEST  {self.best_score}")

    def _play_direction(self, direction: Direction) -> bool:
        if self.busy:
            return False
        next_state, _, changed = self.engine.step(self.state, direction)
        if not changed:
            return False
        self.state = next_state
        self.best_score = max(self.best_score, self.state.score)
        self._render()
        self._check_end_conditions()
        return True

    def _check_end_conditions(self) -> None:
        if self.state.won and not self.win_message_shown:
            self.win_message_shown = True
            messagebox.showinfo("2048 reached", "Congratulations! You reached 2048.")
        if self.state.terminal:
            self.autoplay_enabled = False
            self.autoplay_button.configure(text="AI: autoplay")
            messagebox.showinfo("Game over", f"No legal moves remain.\nScore: {self.state.score}")

    def _on_key_press(self, event: tk.Event) -> None:
        direction = self.KEY_BINDINGS.get(event.keysym) or self.KEY_BINDINGS.get(event.char)
        if direction is not None:
            self._play_direction(direction)

    def new_game(self) -> None:
        if self.busy:
            return
        self.state = self.engine.new_game()
        self.win_message_shown = False
        self._render()

    def _create_agent(self) -> MCTSAgent:
        return MCTSAgent(SearchConfig(simulations=max(1, self.simulations.get())))

    def play_ai_move(self) -> None:
        if self.busy or self.state.terminal:
            return
        self.busy = True
        self.root.configure(cursor="watch")
        self.root.update_idletasks()
        try:
            action = self._create_agent().choose_action(self.state)
        finally:
            self.busy = False
            self.root.configure(cursor="")
        if action is not None:
            self._play_direction(action)

    def toggle_autoplay(self) -> None:
        if self.busy:
            return
        self.autoplay_enabled = not self.autoplay_enabled
        self.autoplay_button.configure(
            text="Stop autoplay" if self.autoplay_enabled else "AI: autoplay"
        )
        if self.autoplay_enabled:
            self.root.after(10, self._autoplay_step)

    def _autoplay_step(self) -> None:
        if not self.autoplay_enabled:
            return
        if self.state.terminal:
            self.autoplay_enabled = False
            self.autoplay_button.configure(text="AI: autoplay")
            self._check_end_conditions()
            return
        self.busy = True
        self.root.configure(cursor="watch")
        self.root.update_idletasks()
        try:
            action = self._create_agent().choose_action(self.state)
        finally:
            self.busy = False
            self.root.configure(cursor="")
        if action is None:
            self.autoplay_enabled = False
            self.autoplay_button.configure(text="AI: autoplay")
            return
        self._play_direction(action)
        if self.autoplay_enabled and not self.state.terminal:
            self.root.after(25, self._autoplay_step)
        else:
            self.autoplay_enabled = False
            self.autoplay_button.configure(text="AI: autoplay")


def main() -> None:
    root = tk.Tk()
    GameApplication(root)
    root.mainloop()
