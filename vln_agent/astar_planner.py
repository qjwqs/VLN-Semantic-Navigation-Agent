"""A* global path planner for the semantic grid map."""

from __future__ import annotations

import heapq

from vln_agent.map_env import Position, SemanticGridMap


class AStarPlanner:
    """Plan shortest paths on a 4-connected grid using A* search."""

    def __init__(self, semantic_map: SemanticGridMap) -> None:
        self.semantic_map = semantic_map

    def plan(self, start: Position, goal: Position) -> tuple[list[Position], dict[str, object]]:
        """Plan a path from start to goal.

        Returns:
            path: A list of grid positions from start to goal. Empty if failed.
            info: Planning statistics and failure reason.
        """
        if not self.semantic_map.is_free(start):
            return [], self._build_info(False, 0, 0, "invalid_start")

        if not self.semantic_map.is_free(goal):
            return [], self._build_info(False, 0, 0, "invalid_goal")

        open_heap: list[tuple[int, int, int, Position]] = []
        closed_set: set[Position] = set()
        came_from: dict[Position, Position] = {}
        g_cost: dict[Position, int] = {start: 0}

        counter = 0
        start_h = self._heuristic(start, goal)
        heapq.heappush(open_heap, (start_h, start_h, counter, start))

        searched_nodes = 0

        while open_heap:
            _, _, _, current = heapq.heappop(open_heap)

            if current in closed_set:
                continue

            closed_set.add(current)
            searched_nodes += 1

            if current == goal:
                path = self._reconstruct_path(came_from, current)
                return path, self._build_info(
                    True,
                    len(path) - 1,
                    searched_nodes,
                    "success",
                )

            for neighbor in self.semantic_map.get_neighbors(current):
                if neighbor in closed_set:
                    continue

                new_g = g_cost[current] + 1
                if new_g >= g_cost.get(neighbor, float("inf")):
                    continue

                came_from[neighbor] = current
                g_cost[neighbor] = new_g
                h = self._heuristic(neighbor, goal)
                f = new_g + h
                counter += 1
                heapq.heappush(open_heap, (f, h, counter, neighbor))

        return [], self._build_info(False, 0, searched_nodes, "no_path")

    def _heuristic(self, position: Position, goal: Position) -> int:
        """Manhattan distance heuristic for 4-connected grid movement."""
        row, col = position
        goal_row, goal_col = goal
        return abs(row - goal_row) + abs(col - goal_col)

    def _reconstruct_path(
        self,
        came_from: dict[Position, Position],
        current: Position,
    ) -> list[Position]:
        """Backtrack parent pointers from goal to start."""
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)

        path.reverse()
        return path

    def _build_info(
        self,
        success: bool,
        path_length: int,
        searched_nodes: int,
        reason: str,
    ) -> dict[str, object]:
        """Create a consistent info dictionary."""
        return {
            "success": success,
            "path_length": path_length,
            "searched_nodes": searched_nodes,
            "reason": reason,
        }

