"""Entry point for the lightweight VLN navigation demo."""

from vln_agent.astar_planner import AStarPlanner
from vln_agent.language_parser import LanguageParser
from vln_agent.map_env import SemanticGridMap
from vln_agent.navigation_agent import NavigationAgent
from vln_agent.visualizer import NavigationVisualizer


def print_map_summary(semantic_map: SemanticGridMap) -> None:
    """Print basic semantic map information."""
    summary = semantic_map.summary()

    print("Map summary")
    print("-" * 40)
    print(f"Map size: {summary['height']} x {summary['width']}")
    print(f"Start position: {summary['start']}")
    print(f"Number of obstacles: {summary['num_obstacles']}")
    print()
    print("Semantic landmarks:")
    for name, position in summary["landmarks"].items():
        landmark_type = "blocking" if semantic_map.is_blocking_landmark(name) else "reachable"
        nearby = semantic_map.get_nearby_free_position(name)
        print(f"- {name}: {position}, type={landmark_type}, nearby_free={nearby}")


def run_parser_demo(semantic_map: SemanticGridMap) -> None:
    """Run several language parsing examples."""
    parser = LanguageParser(list(semantic_map.landmarks.keys()))
    instructions = [
        "先去桌子旁边，再到门口",
        "绕开障碍物，去充电桩",
        "从当前位置移动到实验台附近",
        "先到书架，再去沙发",
        "去冰箱",
    ]

    print()
    print("Language parser demo")
    print("-" * 40)
    for instruction in instructions:
        result = parser.parse(instruction)
        print(f"Instruction: {instruction}")
        print(f"Parsed result: {result}")
        print()


def run_astar_demo(semantic_map: SemanticGridMap) -> None:
    """Run a single-goal A* planning example."""
    planner = AStarPlanner(semantic_map)
    start = semantic_map.start
    goal = semantic_map.get_landmark_position("充电桩")

    print("A* planner demo")
    print("-" * 40)
    if goal is None:
        print("Goal landmark not found.")
        return

    path, info = planner.plan(start, goal)
    print(f"Start: {start}")
    print(f"Goal: {goal} (充电桩)")
    print(f"Planning info: {info}")
    print(f"Path: {path}")
    print()


def run_navigation_agent_demo(semantic_map: SemanticGridMap) -> None:
    """Run multi-step navigation examples."""
    agent = NavigationAgent(semantic_map)
    instructions = [
        "先去桌子旁边，再到门口",
        "绕开障碍物，去充电桩",
        "从当前位置移动到实验台附近",
        "先到书架，再去沙发",
        "去冰箱",
    ]

    print("Multi-step navigation agent demo")
    print("-" * 40)
    for instruction in instructions:
        result = agent.navigate(instruction)
        print(f"Instruction: {instruction}")
        print(
            "Result: "
            f"success={result['success']}, "
            f"total_path_length={result['total_path_length']}, "
            f"total_searched_nodes={result['total_searched_nodes']}, "
            f"failure_reason={result['failure_reason']}"
        )

        for index, step in enumerate(result["steps"], start=1):
            print(
                f"  Step {index}: "
                f"target={step['target']}, "
                f"start={step['start']}, "
                f"goal={step['goal']}, "
                f"goal_type={step['goal_type']}, "
                f"path_length={step['path_length']}, "
                f"searched_nodes={step['searched_nodes']}, "
                f"success={step['success']}, "
                f"reason={step['reason']}"
            )

        print(f"Full path: {result['full_path']}")
        print()


def run_visualization_demo(semantic_map: SemanticGridMap) -> None:
    """Save a visualization figure for one successful navigation result."""
    agent = NavigationAgent(semantic_map)
    visualizer = NavigationVisualizer(semantic_map)
    instruction = "先去桌子旁边，再到门口"
    result = agent.navigate(instruction)
    output_path = visualizer.plot_result(result, "outputs/figures/navigation_demo.png")

    print("Visualization demo")
    print("-" * 40)
    print(f"Instruction: {instruction}")
    print(f"Saved figure: {output_path}")
    print()


def main() -> None:
    semantic_map = SemanticGridMap()

    print("Lightweight VLN Navigation Agent")
    print("=" * 40)
    print_map_summary(semantic_map)
    run_parser_demo(semantic_map)
    run_astar_demo(semantic_map)
    run_navigation_agent_demo(semantic_map)
    run_visualization_demo(semantic_map)


if __name__ == "__main__":
    main()
