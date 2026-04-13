"""Navigation control logic for following a planned path."""

from __future__ import annotations

import numpy as np

GridCell = tuple[int, int]


class WaypointController:
    """Follows the A* path and decides when replanning is needed."""

    def __init__(self) -> None:
        self.current_path: list[GridCell] = []

    def update_path(self, path: list[GridCell]) -> None:
        self.current_path = path

    def get_target_cell(self, agent_pose: np.ndarray) -> GridCell | None:
        if not self.current_path:
            return None

        position = np.array(agent_pose, dtype=np.float32)
        best_index = 0
        best_distance = float("inf")

        for index, cell in enumerate(self.current_path):
            center = np.array([cell[0] + 0.5, cell[1] + 0.5], dtype=np.float32)
            distance = float(np.linalg.norm(center - position))
            if distance < best_distance:
                best_distance = distance
                best_index = index

        next_index = min(best_index + 1, len(self.current_path) - 1)
        return self.current_path[next_index]

    def path_is_blocked(self, occupancy_grid: np.ndarray, current_cell: GridCell) -> bool:
        if not self.current_path:
            return True

        if current_cell not in self.current_path:
            relevant_path = self.current_path
        else:
            start_index = self.current_path.index(current_cell)
            relevant_path = self.current_path[start_index + 1 :]

        for x, y in relevant_path[:6]:
            if occupancy_grid[y, x] == 1:
                return True
        return False

