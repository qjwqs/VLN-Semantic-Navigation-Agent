"""Semantic grid map environment for the lightweight VLN navigation demo."""

from __future__ import annotations


Position = tuple[int, int]


class SemanticGridMap:
    """A simple 2D semantic grid map.

    Grid convention:
    - A position is represented as (row, col).
    - row increases from top to bottom.
    - col increases from left to right.
    - 0 means free space.
    - 1 means obstacle or blocking furniture.
    """

    FREE = 0
    OBSTACLE = 1

    def __init__(self, height: int = 12, width: int = 16) -> None:
        self.height = height
        self.width = width
        self.start: Position = (10, 1)

        self.obstacles: set[Position] = set()
        self.landmarks: dict[str, Position] = {}
        self.blocking_landmarks: set[str] = set()

        self._build_default_map()

    def _build_default_map(self) -> None:
        """Create a small indoor-like semantic map."""
        self.obstacles.clear()
        self.landmarks.clear()
        self.blocking_landmarks.clear()

        # Room walls / fixed obstacles.
        for row in range(self.height):
            self.obstacles.add((row, 0))
            self.obstacles.add((row, self.width - 1))

        for col in range(self.width):
            self.obstacles.add((0, col))
            self.obstacles.add((self.height - 1, col))

        # Internal walls with two gaps.
        for row in range(2, 10):
            if row not in (4, 8):
                self.obstacles.add((row, 7))

        for col in range(3, 13):
            if col not in (5, 10):
                self.obstacles.add((6, col))

        self.landmarks = {
            "门口": (1, 2),
            "桌子": (3, 4),
            "沙发": (9, 4),
            "书架": (2, 12),
            "充电桩": (9, 13),
            "实验台": (4, 11),
        }

        # These landmarks occupy space and should not be crossed.
        self.blocking_landmarks = {"桌子", "沙发", "书架", "实验台"}
        for name in self.blocking_landmarks:
            self.obstacles.add(self.landmarks[name])

    def in_bounds(self, position: Position) -> bool:
        """Return True if the position is inside the grid."""
        row, col = position
        return 0 <= row < self.height and 0 <= col < self.width

    def is_obstacle(self, position: Position) -> bool:
        """Return True if the position is blocked."""
        return position in self.obstacles

    def is_free(self, position: Position) -> bool:
        """Return True if the position can be occupied by the agent."""
        return self.in_bounds(position) and not self.is_obstacle(position)

    def get_landmark_position(self, name: str) -> Position | None:
        """Return the landmark coordinate, or None if the name is unknown."""
        return self.landmarks.get(name)

    def is_blocking_landmark(self, name: str) -> bool:
        """Return True if this landmark itself is not traversable."""
        return name in self.blocking_landmarks

    def get_neighbors(self, position: Position) -> list[Position]:
        """Return 4-connected free neighbors."""
        row, col = position
        candidates = [
            (row - 1, col),
            (row + 1, col),
            (row, col - 1),
            (row, col + 1),
        ]
        return [pos for pos in candidates if self.is_free(pos)]

    def get_nearby_free_position(self, name: str) -> Position | None:
        """Find a free grid cell next to a semantic landmark.

        This is used for fuzzy instructions such as "go near the table".
        The search first checks the four cells around the landmark, then
        expands by Manhattan distance if all adjacent cells are blocked.
        """
        landmark = self.get_landmark_position(name)
        if landmark is None:
            return None

        if self.is_free(landmark):
            return landmark

        landmark_row, landmark_col = landmark
        for radius in range(1, max(self.height, self.width)):
            candidates: list[Position] = []
            for dr in range(-radius, radius + 1):
                dc = radius - abs(dr)
                candidates.append((landmark_row + dr, landmark_col + dc))
                if dc != 0:
                    candidates.append((landmark_row + dr, landmark_col - dc))

            for candidate in candidates:
                if self.is_free(candidate):
                    return candidate

        return None

    def to_grid(self) -> list[list[int]]:
        """Convert obstacle set to a 2D list for printing or visualization."""
        grid = [[self.FREE for _ in range(self.width)] for _ in range(self.height)]
        for row, col in self.obstacles:
            if self.in_bounds((row, col)):
                grid[row][col] = self.OBSTACLE
        return grid

    def summary(self) -> dict[str, object]:
        """Return a compact summary for debugging and demo output."""
        return {
            "height": self.height,
            "width": self.width,
            "start": self.start,
            "landmarks": self.landmarks,
            "blocking_landmarks": sorted(self.blocking_landmarks),
            "num_obstacles": len(self.obstacles),
        }

