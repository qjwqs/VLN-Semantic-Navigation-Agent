"""Visualization utilities for semantic map and navigation trajectories."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

from vln_agent.map_env import Position, SemanticGridMap


class NavigationVisualizer:
    """Draw semantic grid maps and planned navigation paths."""

    def __init__(self, semantic_map: SemanticGridMap) -> None:
        self.semantic_map = semantic_map
        self.path_colors = ["#2563eb", "#dc2626", "#16a34a", "#9333ea", "#ea580c"]
        self._configure_fonts()

    def plot_result(
        self,
        result: dict[str, object],
        save_path: str | Path | None = None,
    ) -> Path | None:
        """Plot one navigation result and optionally save it to an image file."""
        fig, ax = plt.subplots(figsize=(10, 7))
        self._draw_grid(ax)
        self._draw_landmarks(ax)
        self._draw_start(ax)
        self._draw_step_paths(ax, result)

        instruction = result["instruction"]
        success = result["success"]
        length = result["total_path_length"]
        searched = result["total_searched_nodes"]
        ax.set_title(
            f"Instruction: {instruction}\n"
            f"success={success}, path_length={length}, searched_nodes={searched}",
            fontsize=12,
        )

        ax.legend(loc="upper right", bbox_to_anchor=(1.24, 1.0))
        fig.tight_layout()

        output_path = None
        if save_path is not None:
            output_path = Path(save_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(output_path, dpi=180, bbox_inches="tight")

        plt.close(fig)
        return output_path

    def _draw_grid(self, ax: plt.Axes) -> None:
        """Draw free cells and obstacles."""
        grid = np.array(self.semantic_map.to_grid())
        cmap = ListedColormap(["#f8fafc", "#1f2937"])
        ax.imshow(grid, cmap=cmap, origin="upper")

        ax.set_xticks(np.arange(-0.5, self.semantic_map.width, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, self.semantic_map.height, 1), minor=True)
        ax.grid(which="minor", color="#cbd5e1", linewidth=0.6)
        ax.tick_params(which="minor", bottom=False, left=False)

        ax.set_xticks(range(self.semantic_map.width))
        ax.set_yticks(range(self.semantic_map.height))
        ax.set_xlabel("col")
        ax.set_ylabel("row")

    def _draw_landmarks(self, ax: plt.Axes) -> None:
        """Draw semantic landmarks with different markers."""
        for name, position in self.semantic_map.landmarks.items():
            row, col = position
            if self.semantic_map.is_blocking_landmark(name):
                ax.scatter(col, row, marker="s", s=130, color="#f97316", label="_nolegend_")
            else:
                ax.scatter(col, row, marker="D", s=110, color="#22c55e", label="_nolegend_")

            ax.text(
                col + 0.18,
                row - 0.18,
                name,
                fontsize=9,
                color="#111827",
                bbox={"facecolor": "white", "alpha": 0.75, "edgecolor": "none", "pad": 1.5},
            )

        ax.scatter([], [], marker="s", s=100, color="#f97316", label="blocking landmark")
        ax.scatter([], [], marker="D", s=90, color="#22c55e", label="reachable landmark")

    def _draw_start(self, ax: plt.Axes) -> None:
        """Draw the start position."""
        row, col = self.semantic_map.start
        ax.scatter(col, row, marker="*", s=230, color="#eab308", edgecolor="#111827", label="start")
        ax.text(col + 0.18, row - 0.18, "start", fontsize=9, color="#111827")

    def _draw_step_paths(self, ax: plt.Axes, result: dict[str, object]) -> None:
        """Draw each successful sub-path with a separate color."""
        steps = result["steps"]
        for index, step in enumerate(steps):
            path = step["path"]
            if not path:
                continue

            color = self.path_colors[index % len(self.path_colors)]
            rows = [position[0] for position in path]
            cols = [position[1] for position in path]
            ax.plot(cols, rows, color=color, linewidth=2.6, marker="o", markersize=3.8, label=f"step {index + 1}")

            goal = step["goal"]
            if goal is not None:
                self._draw_goal(ax, goal, color, index + 1)

    def _draw_goal(self, ax: plt.Axes, goal: Position, color: str, step_index: int) -> None:
        """Draw one sub-goal."""
        row, col = goal
        ax.scatter(col, row, marker="X", s=160, color=color, edgecolor="white", linewidth=1.2)
        ax.text(col + 0.18, row + 0.32, f"G{step_index}", fontsize=9, color=color, weight="bold")

    def _configure_fonts(self) -> None:
        """Use common Chinese fonts when available."""
        plt.rcParams["font.sans-serif"] = [
            "Microsoft YaHei",
            "SimHei",
            "Noto Sans CJK SC",
            "Arial Unicode MS",
            "DejaVu Sans",
        ]
        plt.rcParams["axes.unicode_minus"] = False

