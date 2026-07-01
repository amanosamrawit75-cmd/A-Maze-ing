"""Tests for maze generation."""

from maze.generator import EAST, WEST, MazeGenerator, wall_is_open
from maze.solver import shortest_path


def test_generator_creates_correct_size() -> None:
    """Generated grid should match requested dimensions."""
    generator = MazeGenerator(10, 10, seed=42, entry=(0, 0), exit_cell=(9, 9))
    grid = generator.generate()
    assert len(grid) == 10
    assert len(grid[0]) == 10


def test_solver_finds_path() -> None:
    """Generated maze should have a path from entry to exit."""
    generator = MazeGenerator(10, 10, seed=42, entry=(0, 0), exit_cell=(9, 9))
    grid = generator.generate()
    path = shortest_path(grid, (0, 0), (9, 9), generator.get_blocked_cells())
    assert set(path) <= {"N", "E", "S", "W"}
    assert len(path) > 0


def test_neighbour_walls_match() -> None:
    """East and west walls must match between neighbouring cells."""
    generator = MazeGenerator(8, 8, seed=1)
    grid = generator.generate()
    for y_pos, row in enumerate(grid):
        for x_pos in range(len(row) - 1):
            assert wall_is_open(grid[y_pos][x_pos], EAST) == wall_is_open(
                grid[y_pos][x_pos + 1], WEST
            )
