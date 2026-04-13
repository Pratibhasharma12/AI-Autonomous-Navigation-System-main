"""Simulation environment for a warehouse-style autonomous robot."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np

from config import GRID_HEIGHT, GRID_WIDTH, ROBOT_SPEED

GridCell = tuple[int, int]


@dataclass
class DynamicObstacle:
    """Obstacle that moves back and forth along a predefined route."""

    route: list[GridCell]
    move_interval: int = 8
    current_index: int = 0
    direction: int = 1

    @property
    def position(self) -> GridCell:
        return self.route[self.current_index]

    def update(self, step_count: int) -> None:
        if step_count == 0 or step_count % self.move_interval != 0:
            return

        next_index = self.current_index + self.direction
        if next_index >= len(self.route) or next_index < 0:
            self.direction *= -1
            next_index = self.current_index + self.direction
        self.current_index = next_index


class SimulationEnvironment:
    """Maintains the map, robot state, and obstacle motion."""

    def __init__(self) -> None:
        self.width = GRID_WIDTH
        self.height = GRID_HEIGHT
        self.start_cell: GridCell = (1, 1)
        self.goal_cell: GridCell = (18, 13)
        self.static_obstacles = self._build_static_obstacles()
        self.dynamic_obstacles = self._build_dynamic_obstacles()
        self.step_count = 0
        self.reset()

    def reset(self) -> None:
        self.agent_pose = np.array(
            [self.start_cell[0] + 0.5, self.start_cell[1] + 0.5], dtype=np.float32
        )
        self.agent_trail: list[tuple[float, float]] = [tuple(self.agent_pose)]
        self.collisions = 0
        self.success = False
        self.step_count = 0
        for obstacle in self.dynamic_obstacles:
            obstacle.current_index = 0
            obstacle.direction = 1

    def _build_static_obstacles(self) -> set[GridCell]:
        obstacles: set[GridCell] = set()

        for x in range(self.width):
            obstacles.add((x, 0))
            obstacles.add((x, self.height - 1))
        for y in range(self.height):
            obstacles.add((0, y))
            obstacles.add((self.width - 1, y))

        shelf_columns = [4, 8, 12, 16]
        for column in shelf_columns:
            for row in range(2, self.height - 2):
                if row in {5, 10}:
                    continue
                obstacles.add((column, row))

        for x in range(9, 12):
            for y in range(6, 9):
                obstacles.add((x, y))

        obstacles.discard(self.start_cell)
        obstacles.discard(self.goal_cell)
        return obstacles

    def _build_dynamic_obstacles(self) -> list[DynamicObstacle]:
        return [
            DynamicObstacle(route=[(6, 5), (7, 5), (8, 5), (9, 5), (10, 5)], move_interval=6),
            DynamicObstacle(route=[(13, 10), (13, 9), (13, 8), (13, 7)], move_interval=7),
        ]

    def pose_to_cell(self, pose: np.ndarray | tuple[float, float]) -> GridCell:
        x, y = pose
        return int(np.clip(x, 0, self.width - 1)), int(np.clip(y, 0, self.height - 1))

    @property
    def agent_cell(self) -> GridCell:
        return self.pose_to_cell(self.agent_pose)

    def get_dynamic_obstacle_cells(self) -> set[GridCell]:
        return {obstacle.position for obstacle in self.dynamic_obstacles}

    def get_all_obstacle_cells(self) -> set[GridCell]:
        return self.static_obstacles | self.get_dynamic_obstacle_cells()

    def update(self) -> None:
        self.step_count += 1
        for obstacle in self.dynamic_obstacles:
            obstacle.update(self.step_count)

    def is_blocked(self, cell: GridCell, ignore: Iterable[GridCell] | None = None) -> bool:
        ignore_set = set(ignore or [])
        return cell in self.get_all_obstacle_cells() and cell not in ignore_set

    def move_towards(self, target_cell: GridCell) -> None:
        target = np.array([target_cell[0] + 0.5, target_cell[1] + 0.5], dtype=np.float32)
        direction = target - self.agent_pose
        distance = float(np.linalg.norm(direction))

        if distance < 1e-6:
            return

        direction = direction / distance
        proposed_pose = self.agent_pose + direction * min(ROBOT_SPEED, distance)
        proposed_cell = self.pose_to_cell(proposed_pose)

        if self.is_blocked(proposed_cell, ignore={self.goal_cell, self.agent_cell}):
            self.collisions += 1
            return

        self.agent_pose = proposed_pose
        self.agent_trail.append(tuple(self.agent_pose))

        if np.linalg.norm(target - self.agent_pose) < 0.35:
            self.agent_pose = target
            self.agent_trail.append(tuple(self.agent_pose))

        if self.agent_cell == self.goal_cell:
            self.success = True

