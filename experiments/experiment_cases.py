"""Predefined experiment cases for navigation evaluation."""

from __future__ import annotations


EXPERIMENT_CASES = [
    {
        "name": "single_goal_charging_station",
        "instruction": "去充电桩",
        "expected_success": True,
        "description": "Single-goal navigation to a reachable landmark.",
    },
    {
        "name": "multi_goal_table_to_door",
        "instruction": "先去桌子旁边，再到门口",
        "expected_success": True,
        "description": "Multi-step navigation with a nearby blocking landmark.",
    },
    {
        "name": "fuzzy_lab_bench",
        "instruction": "从当前位置移动到实验台附近",
        "expected_success": True,
        "description": "Fuzzy nearby expression for a blocking landmark.",
    },
    {
        "name": "multi_goal_bookshelf_to_sofa",
        "instruction": "先到书架，再去沙发",
        "expected_success": True,
        "description": "Two-stage navigation between blocking landmarks.",
    },
    {
        "name": "unknown_target_fridge",
        "instruction": "去冰箱",
        "expected_success": False,
        "description": "Failure case for an unknown semantic landmark.",
    },
]

