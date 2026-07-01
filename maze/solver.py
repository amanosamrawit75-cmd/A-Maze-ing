"""Shortest path solver for generated mazes."""

from __future__ import annotations

from collections import deque
from typing import Deque, Dict, List, Optional, Set, Tuple

from maze.generator import DIRECTIONS, wall_is_open
from maze.models import Coordinate


class MazeSolveError(RuntimeError):
    """Raised when a maze cannot be solved."""


def shortest_path(
    grid: List[List[int]],
    entry: Coordinate,
    exit_cell: Coordinate,
    blocked_cells: Optional[Set[Coordinate]] = None,
) -> str:
    """Find the shortest path from entry to exit using BFS.

    Args:
        grid: Maze grid encoded with wall bits.
        entry: Starting coordinate.
        exit_cell: Target coordinate.
        blocked_cells: Fully closed cells reserved for the 42 pattern.

    Returns:
        A string using N, E, S, W moves.

    Raises:
        MazeSolveError: If no path exists.
    """
    blocked = blocked_cells or set()
    height = len(grid)
    width = len(grid[0]) if height else 0
    queue: Deque[Coordinate] = deque([entry])
    came_from: Dict[Coordinate, Tuple[Coordinate, str]] = {}
    visited = {entry}

    while queue:
        current = queue.popleft()
        if current == exit_cell:
            return _rebuild_path(came_from, entry, exit_cell)
        x_pos, y_pos = current
        for dx, dy, wall, _opposite_wall, letter in DIRECTIONS:
            if not wall_is_open(grid[y_pos][x_pos], wall):
                continue
            next_cell = (x_pos + dx, y_pos + dy)
            nx_pos, ny_pos = next_cell
            if not (0 <= nx_pos < width and 0 <= ny_pos < height):
                continue
            if next_cell in blocked or next_cell in visited:
                continue
            visited.add(next_cell)
            came_from[next_cell] = (current, letter)
            queue.append(next_cell)

    raise MazeSolveError("No valid path found from entry to exit.")


def _rebuild_path(
    came_from: Dict[Coordinate, Tuple[Coordinate, str]],
    entry: Coordinate,
    exit_cell: Coordinate,
) -> str:
    """Rebuild path letters after BFS reaches the exit."""
    current = exit_cell
    letters: List[str] = []
    while current != entry:
        previous, letter = came_from[current]
        letters.append(letter)
        current = previous
    letters.reverse()
    return "".join(letters)


def path_coordinates(entry: Coordinate, path: str) -> Set[Coordinate]:
    """Convert a path string into a set of coordinates."""
    x_pos, y_pos = entry
    coordinates: Set[Coordinate] = {entry}
    moves = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
    for letter in path:
        dx, dy = moves[letter]
        x_pos += dx
        y_pos += dy
        coordinates.add((x_pos, y_pos))
    return coordinates
