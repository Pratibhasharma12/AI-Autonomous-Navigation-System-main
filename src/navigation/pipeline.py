"""End-to-end autonomous navigation pipeline."""

from __future__ import annotations

import time
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import pygame

from config import (
    FPS,
    OUTPUT_DIR,
    REPLAN_INTERVAL,
    SCREENSHOT_DIR,
    VIDEO_DIR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from src.navigation.controller import WaypointController
from src.perception.vision import VisionPerception
from src.planning.astar import AStarPlanner
from src.simulation.environment import SimulationEnvironment
from src.simulation.renderer import SimulationRenderer
from src.utils.io_utils import ensure_output_dirs, save_json


class AutonomousNavigationPipeline:
    """Coordinates perception, planning, control, and visualization."""

    def __init__(self, enable_display: bool = True, save_video: bool = False, fps: int = FPS):
        self.enable_display = enable_display
        self.save_video = save_video
        self.fps = fps

        self.environment = SimulationEnvironment()
        self.renderer = SimulationRenderer()
        self.perception = VisionPerception()
        self.planner = AStarPlanner()
        self.controller = WaypointController()

        self.replans = 0
        self.metrics: dict[str, list[float]] = {
            "step": [],
            "distance_to_goal": [],
            "path_length": [],
        }

        ensure_output_dirs()
        self.video_writer: cv2.VideoWriter | None = None

        if self.enable_display:
            pygame.init()
            self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
            pygame.display.set_caption("AI Autonomous Navigation Simulation")
            self.clock = pygame.time.Clock()
        else:
            self.screen = None
            self.clock = None

        if self.save_video:
            video_path = VIDEO_DIR / "autonomous_navigation_demo.avi"
            fourcc = cv2.VideoWriter_fourcc(*"XVID")
            self.video_writer = cv2.VideoWriter(
                str(video_path),
                fourcc,
                max(self.fps, 1),
                (WINDOW_WIDTH, WINDOW_HEIGHT),
            )

    def run(self, max_steps: int) -> dict[str, str | int | float | bool]:
        start_time = time.time()
        path: list[tuple[int, int]] = []
        status = "failed"
        dashboard_frame = self.renderer.render_dashboard(
            self.environment,
            self.renderer.render_sensor_view(self.environment),
            [],
            {"step": 0, "goal_reached": False, "path_length": 0, "replans": 0},
            {"obstacle_count": 0, "dynamic_count": 0},
        )

        for step in range(max_steps):
            if self.enable_display and self._should_close():
                status = "closed_by_user"
                break

            self.environment.update()
            sensor_frame = self.renderer.render_sensor_view(self.environment)
            perception_output = self.perception.process(sensor_frame)

            need_replan = (
                not path
                or step % REPLAN_INTERVAL == 0
                or self.controller.path_is_blocked(
                    perception_output.occupancy_grid, self.environment.agent_cell
                )
            )

            if need_replan:
                planning_grid = perception_output.occupancy_grid.copy()
                sx, sy = self.environment.agent_cell
                gx, gy = self.environment.goal_cell
                planning_grid[sy, sx] = 0
                planning_grid[gy, gx] = 0
                path = self.planner.plan(
                    planning_grid,
                    self.environment.agent_cell,
                    self.environment.goal_cell,
                )
                self.controller.update_path(path)
                self.replans += 1

            target_cell = self.controller.get_target_cell(self.environment.agent_pose)
            if target_cell is not None:
                self.environment.move_towards(target_cell)

            telemetry = {
                "step": step,
                "goal_reached": self.environment.success,
                "path_length": len(path),
                "replans": self.replans,
            }
            detection_summary = {
                "obstacle_count": perception_output.obstacle_count,
                "dynamic_count": perception_output.dynamic_count,
            }

            dashboard_frame = self.renderer.render_dashboard(
                self.environment,
                sensor_frame,
                path,
                telemetry,
                detection_summary,
            )

            self._record_metrics(step, path)
            self._display_frame(dashboard_frame)
            self._write_video(dashboard_frame)

            if self.environment.success:
                status = "success"
                break

        if status == "failed" and self.environment.success:
            status = "success"

        runtime_seconds = round(time.time() - start_time, 2)
        self._save_artifacts(dashboard_frame, status, runtime_seconds)
        self._cleanup()

        return {
            "status": status,
            "goal_reached": self.environment.success,
            "steps_executed": len(self.metrics["step"]),
            "replans": self.replans,
            "blocked_moves": self.environment.collisions,
            "runtime_seconds": runtime_seconds,
            "final_screenshot": str(SCREENSHOT_DIR / "final_run.png"),
            "metrics_plot": str(OUTPUT_DIR / "navigation_metrics.png"),
            "summary_file": str(OUTPUT_DIR / "run_summary.json"),
        }

    def _should_close(self) -> bool:
        assert self.screen is not None
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return True
        return False

    def _display_frame(self, frame_bgr: np.ndarray) -> None:
        if not self.enable_display:
            return

        assert self.screen is not None
        assert self.clock is not None

        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        surface = pygame.surfarray.make_surface(np.transpose(frame_rgb, (1, 0, 2)))
        self.screen.blit(surface, (0, 0))
        pygame.display.flip()
        self.clock.tick(self.fps)

    def _write_video(self, frame_bgr: np.ndarray) -> None:
        if self.video_writer is not None:
            self.video_writer.write(frame_bgr)

    def _record_metrics(self, step: int, path: list[tuple[int, int]]) -> None:
        goal_center = np.array(
            [self.environment.goal_cell[0] + 0.5, self.environment.goal_cell[1] + 0.5],
            dtype=np.float32,
        )
        distance = float(np.linalg.norm(goal_center - self.environment.agent_pose))
        self.metrics["step"].append(step)
        self.metrics["distance_to_goal"].append(distance)
        self.metrics["path_length"].append(len(path))

    def _save_artifacts(self, final_frame: np.ndarray, status: str, runtime_seconds: float) -> None:
        final_screenshot = SCREENSHOT_DIR / "final_run.png"
        cv2.imwrite(str(final_screenshot), final_frame)
        self._save_metrics_plot(OUTPUT_DIR / "navigation_metrics.png")

        summary = {
            "status": status,
            "goal_reached": self.environment.success,
            "steps_executed": len(self.metrics["step"]),
            "replans": self.replans,
            "blocked_moves": self.environment.collisions,
            "runtime_seconds": runtime_seconds,
            "final_agent_cell": self.environment.agent_cell,
            "goal_cell": self.environment.goal_cell,
        }
        save_json(OUTPUT_DIR / "run_summary.json", summary)

    def _save_metrics_plot(self, file_path: Path) -> None:
        plt.figure(figsize=(10, 4.5))
        plt.plot(self.metrics["step"], self.metrics["distance_to_goal"], label="Distance to Goal")
        plt.plot(self.metrics["step"], self.metrics["path_length"], label="Planned Path Length")
        plt.xlabel("Simulation Step")
        plt.ylabel("Value")
        plt.title("Navigation Metrics")
        plt.grid(True, alpha=0.3)
        plt.legend()
        plt.tight_layout()
        plt.savefig(file_path)
        plt.close()

    def _cleanup(self) -> None:
        if self.video_writer is not None:
            self.video_writer.release()
        if self.enable_display:
            pygame.quit()
