"""Rule-based Chinese instruction parser for lightweight VLN navigation."""

from __future__ import annotations


class LanguageParser:
    """Parse Chinese navigation instructions into ordered semantic targets."""

    def __init__(self, landmark_names: list[str]) -> None:
        self.landmark_names = landmark_names
        self.nearby_words = ["附近", "旁边", "边上", "周围"]
        self.avoid_words = ["绕开", "避开", "不要撞", "避障"]

    def parse(self, instruction: str) -> dict[str, object]:
        """Parse one instruction into a simple structured result."""
        text = instruction.strip()
        targets = self._extract_targets_in_order(text)
        nearby_targets = self._extract_nearby_targets(text, targets)
        constraints = self._extract_constraints(text)

        if not text:
            return {
                "success": False,
                "instruction": instruction,
                "targets": [],
                "nearby_targets": [],
                "constraints": constraints,
                "error": "empty_instruction",
                "message": "指令为空，请输入导航目标。",
            }

        if not targets:
            return {
                "success": False,
                "instruction": instruction,
                "targets": [],
                "nearby_targets": [],
                "constraints": constraints,
                "error": "unknown_target",
                "message": "没有识别到地图中的语义地标。",
            }

        return {
            "success": True,
            "instruction": instruction,
            "targets": targets,
            "nearby_targets": nearby_targets,
            "constraints": constraints,
            "error": None,
            "message": "parse_success",
        }

    def _extract_targets_in_order(self, text: str) -> list[str]:
        """Find known landmark names by their first appearance in text."""
        matches: list[tuple[int, str]] = []
        for name in self.landmark_names:
            index = text.find(name)
            if index != -1:
                matches.append((index, name))

        matches.sort(key=lambda item: item[0])
        return [name for _, name in matches]

    def _extract_nearby_targets(self, text: str, targets: list[str]) -> list[str]:
        """Detect which targets are modified by words like 'near' or 'beside'."""
        nearby_targets: list[str] = []
        for target in targets:
            target_index = text.find(target)
            if target_index == -1:
                continue

            window_start = target_index
            window_end = min(len(text), target_index + len(target) + 6)
            local_text = text[window_start:window_end]

            if any(word in local_text for word in self.nearby_words):
                nearby_targets.append(target)

        return nearby_targets

    def _extract_constraints(self, text: str) -> list[str]:
        """Extract simple navigation constraints from the instruction."""
        constraints: list[str] = []
        if any(word in text for word in self.avoid_words):
            constraints.append("avoid_obstacles")
        return constraints

