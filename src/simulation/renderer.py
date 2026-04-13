"""Rendering utilities for the simulation."""

from __future__ import annotations

from typing import Any

import cv2
import numpy as np

from config import (
    BACKGROUND_COLOR,
    CELL_SIZE,
    DYNAMIC_OBSTACLE_COLOR,
    GOAL_COLOR,
    GRID_COLOR,
    GRID_HEIGHT,
    GRID_WIDTH,
    HUD_COLOR,
    HUD_WIDTH,
    OBSTACLE_COLOR,
    PATH_COLOR,
    ROBOT_COLOR,
    TEXT_COLOR,
    TITLE,
    TRAIL_COLOR,
)
from src.simulation.environment import SimulationEnvironment


class SimulationRenderer:
    """Renders the simulation world and the dashboard."""

    def __init__(self) -> None:
        self.map_width_px = GRID_WIDTH * CELL_SIZE
        self.map_height_px = GRID_HEIGHT * CELL_SIZE

    def _cell_to_center_px(self, cell: tuple[int, int]) -> tuple[int, int]:
        return (
            int(cell[0] * CELL_SIZE + CELL_SIZE / 2),
            int(cell[1] * CELL_SIZE + CELL_SIZE / 2),
        )

    def _pose_to_center_px(self, pose: tuple[float, float]) -> tuple[int, int]:
        return (int(pose[0] * CELL_SIZE), int(pose[1] * CELL_SIZE))

    def render_sensor_view(self, env: SimulationEnvironment) -> np.ndarray:
        canvas = np.full(
            (self.map_height_px, self.map_width_px, 3),
            BACKGROUND_COLOR,
            dtype=np.uint8,
        )

        for x in range(GRID_WIDTH + 1):
            cv2.line(
                canvas,
                (x * CELL_SIZE, 0),
                (x * CELL_SIZE, self.map_height_px),
                GRID_COLOR,
                1,
            )
        for y in range(GRID_HEIGHT + 1):
            cv2.line(
                canvas,
                (0, y * CELL_SIZE),
                (self.map_width_px, y * CELL_SIZE),
                GRID_COLOR,
                1,
            )

        for cell in env.static_obstacles:
            x, y = cell
            cv2.rectangle(
                canvas,
                (x * CELL_SIZE + 2, y * CELL_SIZE + 2),
                ((x + 1) * CELL_SIZE - 2, (y + 1) * CELL_SIZE - 2),
                OBSTACLE_COLOR,
                thickness=-1,
            )

        for obstacle in env.dynamic_obstacles:
            x, y = obstacle.position
            cv2.rectangle(
                canvas,
                (x * CELL_SIZE + 4, y * CELL_SIZE + 4),
                ((x + 1) * CELL_SIZE - 4, (y + 1) * CELL_SIZE - 4),
                DYNAMIC_OBSTACLE_COLOR,
                thickness=-1,
            )

        cv2.circle(
            canvas,
            self._cell_to_center_px(env.goal_cell),
            CELL_SIZE // 3,
            GOAL_COLOR,
            thickness=-1,
        )

        cv2.circle(
            canvas,
            self._pose_to_center_px(tuple(env.agent_pose)),
            CELL_SIZE // 3,
            ROBOT_COLOR,
            thickness=-1,
        )
        return canvas

    def render_dashboard(
        self,
        env: SimulationEnvironment,
        sensor_frame: np.ndarray,
        path: list[tuple[int, int]] | None,
        telemetry: dict[str, Any],
        detection_summary: dict[str, Any],
    ) -> np.ndarray:
        map_frame = sensor_frame.copy()

        if len(env.agent_trail) > 1:
            trail_points = np.array(
                [self._pose_to_center_px(point) for point in env.agent_trail], dtype=np.int32
            )
            cv2.polylines(map_frame, [trail_points], False, TRAIL_COLOR, 2)

        if path and len(path) > 1:
            path_points = np.array(
                [self._cell_to_center_px(cell) for cell in path], dtype=np.int32
            )
            cv2.polylines(map_frame, [path_points], False, PATH_COLOR, 3)

        cv2.circle(
            map_frame,
            self._pose_to_center_px(tuple(env.agent_pose)),
            CELL_SIZE // 3,
            ROBOT_COLOR,
            thickness=-1,
        )

        hud = np.full((self.map_height_px, HUD_WIDTH, 3), HUD_COLOR, dtype=np.uint8)
        lines = [
            TITLE,
            "",
            f"Step: {telemetry['step']}",
            f"Goal reached: {telemetry['goal_reached']}",
            f"Current cell: {env.agent_cell}",
            f"Goal cell: {env.goal_cell}",
            f"Path length: {telemetry['path_length']}",
            f"Replans: {telemetry['replans']}",
            f"Blocked moves: {env.collisions}",
            f"Dynamic obstacles: {detection_summary['dynamic_count']}",
            f"Detected obstacles: {detection_summary['obstacle_count']}",
            "",
            "Legend",
            "Orange = robot",
            "Green = goal",
            "Blue = obstacles",
            "Sky = planned path",
            "",
            "Press close button",
            "to exit simulation.",
        ]

        y = 35
        for line in lines:
            font_scale = 0.55 if line == TITLE else 0.5
            thickness = 2 if line == TITLE else 1
            cv2.putText(
                hud,
                line,
                (16, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                font_scale,
                TEXT_COLOR,
                thickness,
                cv2.LINE_AA,
            )
            y += 28

        return np.hstack((map_frame, hud))

