"""Computer vision module that extracts robot, goal, and obstacles."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np

from config import CELL_SIZE, GRID_HEIGHT, GRID_WIDTH

GridCell = tuple[int, int]


@dataclass
class PerceptionOutput:
    """Normalized perception result used by planning and control."""

    occupancy_grid: np.ndarray
    obstacle_cells: set[GridCell]
    agent_cell: GridCell
    goal_cell: GridCell
    obstacle_count: int
    dynamic_count: int


class VisionPerception:
    """Detects scene elements from a color-coded simulation frame."""

    def process(self, frame_bgr: np.ndarray) -> PerceptionOutput:
        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)

        blue_mask = cv2.inRange(hsv, (95, 80, 40), (130, 255, 255))
        orange_mask = cv2.inRange(hsv, (5, 80, 80), (25, 255, 255))
        green_mask = cv2.inRange(hsv, (35, 60, 60), (85, 255, 255))

        obstacle_cells: set[GridCell] = set()
        occupancy_grid = np.zeros((GRID_HEIGHT, GRID_WIDTH), dtype=np.uint8)

        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                y1, y2 = y * CELL_SIZE, (y + 1) * CELL_SIZE
                x1, x2 = x * CELL_SIZE, (x + 1) * CELL_SIZE
                cell_slice = blue_mask[y1:y2, x1:x2]
                if np.count_nonzero(cell_slice) > cell_slice.size * 0.18:
                    obstacle_cells.add((x, y))
                    occupancy_grid[y, x] = 1

        agent_cell = self._mask_center_to_cell(orange_mask)
        goal_cell = self._mask_center_to_cell(green_mask)

        dynamic_count = self._estimate_dynamic_obstacles(blue_mask)
        return PerceptionOutput(
            occupancy_grid=occupancy_grid,
            obstacle_cells=obstacle_cells,
            agent_cell=agent_cell,
            goal_cell=goal_cell,
            obstacle_count=len(obstacle_cells),
            dynamic_count=dynamic_count,
        )

    def _mask_center_to_cell(self, mask: np.ndarray) -> GridCell:
        moments = cv2.moments(mask)
        if moments["m00"] == 0:
            return (0, 0)

        center_x = int(moments["m10"] / moments["m00"])
        center_y = int(moments["m01"] / moments["m00"])
        return (center_x // CELL_SIZE, center_y // CELL_SIZE)

    def _estimate_dynamic_obstacles(self, blue_mask: np.ndarray) -> int:
        contours, _ = cv2.findContours(blue_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        small_moving_like = 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if 250 <= area <= 1150:
                small_moving_like += 1
        return small_moving_like

