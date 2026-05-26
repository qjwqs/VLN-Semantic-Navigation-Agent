"""Multi-step navigation agent driven by language instructions."""

from __future__ import annotations

from vln_agent.astar_planner import AStarPlanner
from vln_agent.language_parser import LanguageParser
from vln_agent.map_env import Position, SemanticGridMap


class NavigationAgent:
    """Connect language parsing, semantic grounding, and A* planning."""

    def __init__(self, semantic_map: SemanticGridMap) -> None:
        self.semantic_map = semantic_map
        self.parser = LanguageParser(list(semantic_map.landmarks.keys()))
        self.planner = AStarPlanner(semantic_map)

    def navigate(
        self,
        instruction: str,
        start: Position | None = None,
    ) -> dict[str, object]:
        """Execute a multi-step navigation instruction."""
        current = start if start is not None else self.semantic_map.start
        parse_result = self.parser.parse(instruction)

        if not parse_result["success"]:
            return {
                "instruction": instruction,
                "success": False,
                "parse_result": parse_result,
                "full_path": [],
                "steps": [],
                "total_path_length": 0,
                "total_searched_nodes": 0,
                "failure_reason": parse_result["error"],
            }

        targets = parse_result["targets"]
        nearby_targets = set(parse_result["nearby_targets"])

        full_path: list[Position] = []
        steps: list[dict[str, object]] = []
        total_path_length = 0
        total_searched_nodes = 0

        for target in targets:
            goal, goal_type = self._resolve_goal(target, nearby_targets)
            landmark_position = self.semantic_map.get_landmark_position(target)

            if goal is None:
                step = self._build_failed_step(
                    target=target,
                    start=current,
                    landmark_position=landmark_position,
                    reason="goal_not_found",
                )
                steps.append(step)
                return self._build_result(
                    instruction,
                    False,
                    parse_result,
                    full_path,
                    steps,
                    total_path_length,
                    total_searched_nodes,
                    "goal_not_found",
                )

            path, info = self.planner.plan(current, goal)
            step = {
                "target": target,
                "start": current,
                "goal": goal,
                "landmark_position": landmark_position,
                "goal_type": goal_type,
                "success": info["success"],
                "path_length": info["path_length"],
                "searched_nodes": info["searched_nodes"],
                "reason": info["reason"],
                "path": path,
            }
            steps.append(step)

            total_searched_nodes += int(info["searched_nodes"])

            if not info["success"]:
                return self._build_result(
                    instruction,
                    False,
                    parse_result,
                    full_path,
                    steps,
                    total_path_length,
                    total_searched_nodes,
                    str(info["reason"]),
                )

            total_path_length += int(info["path_length"])
            if not full_path:
                full_path.extend(path)
            else:
                full_path.extend(path[1:])

            current = goal

        return self._build_result(
            instruction,
            True,
            parse_result,
            full_path,
            steps,
            total_path_length,
            total_searched_nodes,
            "success",
        )

    def _resolve_goal(
        self,
        target: str,
        nearby_targets: set[str],
    ) -> tuple[Position | None, str]:
        """Map a semantic target name to a reachable grid cell."""
        landmark_position = self.semantic_map.get_landmark_position(target)
        if landmark_position is None:
            return None, "unknown"

        needs_nearby_goal = (
            target in nearby_targets
            or self.semantic_map.is_blocking_landmark(target)
        )

        if needs_nearby_goal:
            nearby_goal = self.semantic_map.get_nearby_free_position(target)
            return nearby_goal, "nearby_free"

        return landmark_position, "landmark"

    def _build_failed_step(
        self,
        target: str,
        start: Position,
        landmark_position: Position | None,
        reason: str,
    ) -> dict[str, object]:
        """Create a failed step record before A* is called."""
        return {
            "target": target,
            "start": start,
            "goal": None,
            "landmark_position": landmark_position,
            "goal_type": "unknown",
            "success": False,
            "path_length": 0,
            "searched_nodes": 0,
            "reason": reason,
            "path": [],
        }

    def _build_result(
        self,
        instruction: str,
        success: bool,
        parse_result: dict[str, object],
        full_path: list[Position],
        steps: list[dict[str, object]],
        total_path_length: int,
        total_searched_nodes: int,
        failure_reason: str,
    ) -> dict[str, object]:
        """Create a consistent navigation result dictionary."""
        return {
            "instruction": instruction,
            "success": success,
            "parse_result": parse_result,
            "full_path": full_path,
            "steps": steps,
            "total_path_length": total_path_length,
            "total_searched_nodes": total_searched_nodes,
            "failure_reason": failure_reason,
        }

