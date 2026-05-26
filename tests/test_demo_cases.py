"""Basic functional tests for the lightweight VLN navigation demo."""

from __future__ import annotations

from vln_agent.astar_planner import AStarPlanner
from vln_agent.language_parser import LanguageParser
from vln_agent.map_env import SemanticGridMap
from vln_agent.navigation_agent import NavigationAgent


def test_language_parser_multi_target_nearby() -> None:
    semantic_map = SemanticGridMap()
    parser = LanguageParser(list(semantic_map.landmarks.keys()))

    result = parser.parse("先去桌子旁边，再到门口")

    assert result["success"] is True
    assert result["targets"] == ["桌子", "门口"]
    assert result["nearby_targets"] == ["桌子"]


def test_language_parser_unknown_target() -> None:
    semantic_map = SemanticGridMap()
    parser = LanguageParser(list(semantic_map.landmarks.keys()))

    result = parser.parse("去冰箱")

    assert result["success"] is False
    assert result["error"] == "unknown_target"


def test_astar_planner_reachable_goal() -> None:
    semantic_map = SemanticGridMap()
    planner = AStarPlanner(semantic_map)
    goal = semantic_map.get_landmark_position("充电桩")

    assert goal is not None
    path, info = planner.plan(semantic_map.start, goal)

    assert info["success"] is True
    assert path[0] == semantic_map.start
    assert path[-1] == goal
    assert info["path_length"] == len(path) - 1


def test_astar_planner_rejects_blocking_landmark_goal() -> None:
    semantic_map = SemanticGridMap()
    planner = AStarPlanner(semantic_map)
    goal = semantic_map.get_landmark_position("桌子")

    assert goal is not None
    path, info = planner.plan(semantic_map.start, goal)

    assert path == []
    assert info["success"] is False
    assert info["reason"] == "invalid_goal"


def test_navigation_agent_multi_step_success() -> None:
    semantic_map = SemanticGridMap()
    agent = NavigationAgent(semantic_map)

    result = agent.navigate("先去桌子旁边，再到门口")

    assert result["success"] is True
    assert len(result["steps"]) == 2
    assert result["total_path_length"] > 0
    assert result["steps"][0]["goal_type"] == "nearby_free"
    assert result["full_path"][0] == semantic_map.start


def test_navigation_agent_unknown_target_failure() -> None:
    semantic_map = SemanticGridMap()
    agent = NavigationAgent(semantic_map)

    result = agent.navigate("去冰箱")

    assert result["success"] is False
    assert result["failure_reason"] == "unknown_target"
    assert result["steps"] == []

