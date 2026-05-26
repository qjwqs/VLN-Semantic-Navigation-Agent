"""Run batch navigation experiments and save a text summary report."""

from __future__ import annotations

from pathlib import Path

from experiments.experiment_cases import EXPERIMENT_CASES
from vln_agent.map_env import SemanticGridMap
from vln_agent.navigation_agent import NavigationAgent


def run_experiments() -> list[dict[str, object]]:
    """Run all predefined experiment cases."""
    semantic_map = SemanticGridMap()
    agent = NavigationAgent(semantic_map)

    results: list[dict[str, object]] = []
    for case in EXPERIMENT_CASES:
        navigation_result = agent.navigate(case["instruction"])
        results.append(
            {
                "case_name": case["name"],
                "instruction": case["instruction"],
                "description": case["description"],
                "expected_success": case["expected_success"],
                "success": navigation_result["success"],
                "total_path_length": navigation_result["total_path_length"],
                "total_searched_nodes": navigation_result["total_searched_nodes"],
                "failure_reason": navigation_result["failure_reason"],
                "num_steps": len(navigation_result["steps"]),
            }
        )

    return results


def build_report(results: list[dict[str, object]]) -> str:
    """Build a readable experiment summary."""
    total_cases = len(results)
    success_cases = sum(1 for result in results if result["success"])
    matched_cases = sum(
        1
        for result in results
        if result["success"] == result["expected_success"]
    )

    successful_lengths = [
        int(result["total_path_length"])
        for result in results
        if result["success"]
    ]
    avg_path_length = (
        sum(successful_lengths) / len(successful_lengths)
        if successful_lengths
        else 0
    )

    lines = [
        "Lightweight VLN Navigation Agent - Experiment Summary",
        "=" * 60,
        f"Total cases: {total_cases}",
        f"Successful navigation cases: {success_cases}",
        f"Expected-result matched cases: {matched_cases}/{total_cases}",
        f"Average path length of successful cases: {avg_path_length:.2f}",
        "",
        "Case details:",
        "-" * 60,
    ]

    for result in results:
        lines.extend(
            [
                f"Case: {result['case_name']}",
                f"Instruction: {result['instruction']}",
                f"Description: {result['description']}",
                f"Expected success: {result['expected_success']}",
                f"Actual success: {result['success']}",
                f"Steps: {result['num_steps']}",
                f"Total path length: {result['total_path_length']}",
                f"Searched nodes: {result['total_searched_nodes']}",
                f"Failure reason: {result['failure_reason']}",
                "",
            ]
        )

    return "\n".join(lines)


def save_report(report: str, output_path: str | Path) -> Path:
    """Save the experiment report."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")
    return path


def main() -> None:
    results = run_experiments()
    report = build_report(results)
    output_path = save_report(report, "outputs/reports/experiment_summary.txt")
    print(report)
    print(f"Saved report: {output_path}")


if __name__ == "__main__":
    main()

