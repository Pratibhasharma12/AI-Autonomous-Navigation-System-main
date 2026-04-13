"""A* path planner for occupancy grids."""

from __future__ import annotations

import heapq

import numpy as np

GridCell = tuple[int, int]


class AStarPlanner:
    """Grid-based A* planner with 4-neighbor connectivity."""

    def __init__(self) -> None:
        self.neighbors = [(1, 0), (-1, 0), (0, 1), (0, -1)]

    def heuristic(self, a: GridCell, b: GridCell) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    def in_bounds(self, cell: GridCell, grid: np.ndarray) -> bool:
        x, y = cell
        return 0 <= x < grid.shape[1] and 0 <= y < grid.shape[0]

    def is_free(self, cell: GridCell, grid: np.ndarray) -> bool:
        x, y = cell
        return grid[y, x] == 0

    def plan(self, grid: np.ndarray, start: GridCell, goal: GridCell) -> list[GridCell]:
        if not self.in_bounds(start, grid) or not self.in_bounds(goal, grid):
            return []
        if not self.is_free(start, grid):
            return []
        if not self.is_free(goal, grid):
            return []

        frontier: list[tuple[int, GridCell]] = []
        heapq.heappush(frontier, (0, start))
        came_from: dict[GridCell, GridCell | None] = {start: None}
        cost_so_far: dict[GridCell, int] = {start: 0}

        while frontier:
            _, current = heapq.heappop(frontier)
            if current == goal:
                break

            for dx, dy in self.neighbors:
                next_cell = (current[0] + dx, current[1] + dy)
                if not self.in_bounds(next_cell, grid) or not self.is_free(next_cell, grid):
                    continue

                new_cost = cost_so_far[current] + 1
                if next_cell not in cost_so_far or new_cost < cost_so_far[next_cell]:
                    cost_so_far[next_cell] = new_cost
                    priority = new_cost + self.heuristic(next_cell, goal)
                    heapq.heappush(frontier, (priority, next_cell))
                    came_from[next_cell] = current

        if goal not in came_from:
            return []
        return self._reconstruct_path(came_from, start, goal)

    def _reconstruct_path(
        self,
        came_from: dict[GridCell, GridCell | None],
        start: GridCell,
        goal: GridCell,
    ) -> list[GridCell]:
        current = goal
        path = [current]
        while current != start:
            previous = came_from[current]
            if previous is None:
                break
            current = previous
            path.append(current)
        path.reverse()
        return path

