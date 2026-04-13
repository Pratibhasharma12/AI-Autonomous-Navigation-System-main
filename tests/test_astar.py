"""Tests for the path planner."""

import numpy as np

from src.planning.astar import AStarPlanner


def test_astar_finds_valid_path():
    planner = AStarPlanner()
    grid = np.zeros((6, 6), dtype=np.uint8)
    grid[2, 1:5] = 1
    grid[2, 3] = 0

    path = planner.plan(grid, (0, 0), (5, 5))

    assert path[0] == (0, 0)
    assert path[-1] == (5, 5)
    for x, y in path:
        assert grid[y, x] == 0

