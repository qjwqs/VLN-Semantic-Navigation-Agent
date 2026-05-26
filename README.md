# Lightweight VLN Navigation Agent with Semantic Grid Map

一个基于中文语言指令与二维语义栅格地图的轻量级导航 Agent 原型。项目模拟机器人在室内语义地图中根据自然语言指令完成单目标、多目标和模糊目标导航任务，并使用 A* 进行全局路径规划。

> This is a lightweight simulation of language-conditioned navigation, not a full real-world VLN / robotics system.

## Project Motivation

Vision-and-Language Navigation (VLN) 通常要求智能体结合视觉观测和自然语言指令，在三维环境中完成导航任务。完整 VLN 系统通常涉及 RGB/RGB-D 视觉输入、语言模型、三维仿真环境、机器人控制和学习算法。

本项目聚焦其中较基础但关键的一条 pipeline：

```text
Chinese instruction -> language parsing -> semantic target grounding -> A* planning -> multi-step trajectory
```

因此，它不是完整 VLN 系统，而是一个用于理解和展示以下能力的轻量级原型：

- language grounding: 将中文指令中的地标词映射到语义地图目标
- semantic map representation: 使用二维栅格地图表达障碍物、可通行区域和语义地标
- global path planning: 使用 A* 在障碍物环境中搜索路径
- multi-step navigation: 将复杂指令拆分为多个子目标并逐段执行
- experiment analysis: 统计路径长度、搜索节点数、成功率和失败原因

## Features

- 构建二维语义栅格地图
- 支持障碍物、可通行区域、起点和多个语义地标
- 支持地标：门口、桌子、沙发、书架、充电桩、实验台
- 区分 reachable landmarks 和 blocking landmarks
- 支持中文自然语言导航指令
- 支持多目标顺序导航
- 支持“附近 / 旁边”等模糊表达
- 使用 A* 进行全局路径规划
- 统计路径长度、搜索节点数和失败原因
- 保存导航可视化结果图
- 提供 5 个实验案例和 6 个 pytest 功能测试

## Demo

Example instruction:

```text
先去桌子旁边，再到门口
```

Generated navigation result:

![navigation demo](outputs/figures/navigation_demo.png)

## Directory Structure

```text
.
├── README.md
├── requirements.txt
├── main.py
├── vln_agent/
│   ├── __init__.py
│   ├── map_env.py
│   ├── language_parser.py
│   ├── astar_planner.py
│   ├── navigation_agent.py
│   └── visualizer.py
├── experiments/
│   ├── __init__.py
│   ├── experiment_cases.py
│   └── run_experiments.py
├── tests/
│   └── test_demo_cases.py
└── outputs/
    ├── figures/
    │   └── navigation_demo.png
    └── reports/
        └── experiment_summary.txt
```

## Module Design

### `map_env.py`

Defines the semantic grid map environment.

- grid size
- start position
- obstacle cells
- semantic landmarks
- blocking landmarks
- nearby free-cell search
- 4-connected neighbor query

### `language_parser.py`

Implements a rule-based Chinese instruction parser.

It extracts:

- ordered target landmarks
- nearby targets
- simple constraints such as obstacle avoidance
- parsing failure reason for unknown targets

Example output:

```python
{
    "success": True,
    "instruction": "先去桌子旁边，再到门口",
    "targets": ["桌子", "门口"],
    "nearby_targets": ["桌子"],
    "constraints": [],
    "error": None,
    "message": "parse_success",
}
```

### `astar_planner.py`

Implements A* global path planning.

Core components:

- open list
- closed set
- `g_cost`
- Manhattan-distance heuristic `h_cost`
- `f_cost = g_cost + h_cost`
- parent-pointer path reconstruction
- searched-node statistics

### `navigation_agent.py`

Connects language parsing, semantic grounding and A* planning.

The agent:

- parses a natural language instruction
- resolves each semantic target to a reachable grid cell
- automatically uses nearby free cells for blocking landmarks
- plans each sub-path with A*
- concatenates all sub-paths into a full trajectory
- records per-step planning statistics

### `visualizer.py`

Draws and saves navigation results.

The figure includes:

- obstacles
- free cells
- start position
- semantic landmarks
- sub-goals
- multi-step trajectory

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

Run the main demo:

```bash
python main.py
```

This will:

- print the semantic map summary
- run language parser examples
- run one A* planning example
- run multi-step navigation examples
- save a visualization image to `outputs/figures/navigation_demo.png`

## Run Experiments

```bash
python -m experiments.run_experiments
```

The experiment report will be saved to:

```text
outputs/reports/experiment_summary.txt
```

Current experiment summary:

```text
Total cases: 5
Successful navigation cases: 4
Expected-result matched cases: 5/5
Average path length of successful cases: 19.75
```

Experiment cases:

| Case | Instruction | Expected |
| --- | --- | --- |
| single_goal_charging_station | 去充电桩 | success |
| multi_goal_table_to_door | 先去桌子旁边，再到门口 | success |
| fuzzy_lab_bench | 从当前位置移动到实验台附近 | success |
| multi_goal_bookshelf_to_sofa | 先到书架，再去沙发 | success |
| unknown_target_fridge | 去冰箱 | failure |

## Run Tests

```bash
python -m pytest tests
```

Current result:

```text
6 passed
```

The tests cover:

- multi-target language parsing
- unknown-target parsing failure
- reachable A* planning
- invalid blocking-landmark goal rejection
- multi-step navigation success
- unknown-target navigation failure

## Example Output

For the instruction:

```text
先去桌子旁边，再到门口
```

The agent returns two navigation steps:

```text
Step 1: target=桌子, goal_type=nearby_free
Step 2: target=门口, goal_type=landmark
```

This reflects a key design choice: the table itself is a blocking landmark, so the robot should navigate to a nearby free grid cell instead of occupying the table cell.

## Relationship to Real VLN

This project is a simplified prototype inspired by VLN.

What it includes:

- natural-language instruction parsing
- semantic landmark grounding
- map-based navigation
- multi-step instruction execution
- obstacle-aware global planning
- trajectory visualization
- simple experiment analysis

What it does not include:

- RGB/RGB-D visual perception
- 3D simulation
- ROS / ROS2 robot control
- SLAM
- deep learning policy
- reinforcement learning
- real robot deployment

A fair project description is:

```text
Implemented a lightweight language-conditioned navigation agent on a 2D semantic grid map, simulating key VLN components such as language grounding, semantic target representation, global path planning and multi-step task execution.
```

## Limitations

- The language parser is rule-based and only supports predefined landmark names.
- The environment is a hand-crafted 2D grid map, not a 3D simulator.
- The agent uses known global map information and does not perform exploration.
- The project does not use camera input, VLMs, ROS or real robot control.
- A* assumes static obstacles and discrete grid movement.

## Future Work

- Use an LLM to parse instructions into structured JSON.
- Add more complex maps and randomized obstacle layouts.
- Add path-smoothing after A*.
- Support dynamic obstacles and replanning.
- Replace the 2D grid map with a simulator such as Habitat, Gazebo or Isaac Sim.
- Connect the planner output to ROS2 navigation interfaces.
- Use visual input or VLM output to build semantic landmarks automatically.

## Resume-Friendly Description

```text
Lightweight VLN Navigation Agent based on Semantic Grid Map
- Built a language-conditioned navigation agent that parses Chinese navigation instructions into ordered semantic targets on a 2D grid map.
- Implemented multi-step A* path planning with obstacle avoidance, semantic landmark grounding, path visualization and search statistics.
- Designed experiment cases to analyze path length, searched nodes, navigation success rate and failure reasons.
- Simulated key components of VLN systems, including language grounding, semantic map representation, global planning and agent-level task execution.
```

