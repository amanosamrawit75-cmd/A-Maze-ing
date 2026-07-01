"""Reusable maze generation logic for A-Maze-ing."""

from __future__ import annotations

import random
from typing import Dict, List, Optional, Sequence, Set, Tuple

from maze.models import Coordinate

NORTH = 1
EAST = 2
SOUTH = 4
WEST = 8
ALL_WALLS = NORTH | EAST | SOUTH | WEST

Direction = Tuple[int, int, int, int, str]

DIRECTIONS: Sequence[Direction] = (
    (0, -1, NORTH, SOUTH, "N"),
    (1, 0, EAST, WEST, "E"),
    (0, 1, SOUTH, NORTH, "S"),
    (-1, 0, WEST, EAST, "W"),
)


class MazeGenerationError(RuntimeError):
    """Raised when maze generation cannot be completed."""


class MazeGenerator:
    """Generate a maze using recursive backtracking.

    The grid is stored as integers. Each integer encodes closed walls using bits:
    North=1, East=2, South=4, West=8.
    """

    def __init__(
        self,
        width: int,
        height: int,
        seed: Optional[int] = None,
        entry: Coordinate = (0, 0),
        exit_cell: Optional[Coordinate] = None,
        perfect: bool = True,
    ) -> None:
        """Create a maze generator.

        Args:
            width: Maze width in cells.
            height: Maze height in cells.
            seed: Optional random seed for reproducible mazes.
            entry: Entry coordinate.
            exit_cell: Exit coordinate. Defaults to bottom-right cell.
            perfect: Whether to generate a perfect maze.
        """
        if width <= 0 or height <= 0:
            raise MazeGenerationError("Maze width and height must be positive.")
        self.width = width
        self.height = height
        self.seed = seed
        self.entry = entry
        self.exit = exit_cell if exit_cell is not None else (width - 1, height - 1)
        self.perfect = perfect
        self.rng = random.Random(seed)
        self.grid: List[List[int]] = [
            [ALL_WALLS for _ in range(width)] for _ in range(height)
        ]
        self.blocked_cells: Set[Coordinate] = set()
        self.warning: Optional[str] = None

    def generate(self) -> List[List[int]]:
        """Generate and return the maze grid."""
        self.grid = [[ALL_WALLS for _ in range(self.width)] for _ in range(self.height)]
        self.blocked_cells = self._make_42_pattern()
        start = self._first_accessible_cell()
        if start is None:
            raise MazeGenerationError("No accessible cell exists in this maze.")
        self._carve_perfect_maze(start)
        if not self.perfect:
            self._add_extra_openings()
        self._keep_external_borders_closed()
        return self.grid

    def get_grid(self) -> List[List[int]]:
        """Return the current generated grid."""
        return self.grid

    def get_blocked_cells(self) -> Set[Coordinate]:
        """Return cells reserved for the visual 42 pattern."""
        return set(self.blocked_cells)

    def get_warning(self) -> Optional[str]:
        """Return a warning produced during generation, if any."""
        return self.warning

    def _first_accessible_cell(self) -> Optional[Coordinate]:
        """Return the entry cell if possible, otherwise any non-blocked cell."""
        if self.entry not in self.blocked_cells:
            return self.entry
        for y_pos in range(self.height):
            for x_pos in range(self.width):
                cell = (x_pos, y_pos)
                if cell not in self.blocked_cells:
                    return cell
        return None

    def _carve_perfect_maze(self, start: Coordinate) -> None:
        """Carve a perfect maze over all accessible cells."""
        stack: List[Coordinate] = [start]
        visited: Set[Coordinate] = {start}
        while stack:
            current = stack[-1]
            neighbours = [
                item for item in self._neighbours(current) if item[0] not in visited
            ]
            if not neighbours:
                stack.pop()
                continue
            next_cell, wall, opposite_wall = self.rng.choice(neighbours)
            self._remove_wall(current, next_cell, wall, opposite_wall)
            visited.add(next_cell)
            stack.append(next_cell)

        accessible = self.width * self.height - len(self.blocked_cells)
        if len(visited) != accessible:
            raise MazeGenerationError("Maze contains unreachable cells.")

    def _neighbours(self, cell: Coordinate) -> List[Tuple[Coordinate, int, int]]:
        """Return accessible neighbours of a cell."""
        x_pos, y_pos = cell
        result: List[Tuple[Coordinate, int, int]] = []
        for dx, dy, wall, opposite_wall, _letter in DIRECTIONS:
            nx_pos = x_pos + dx
            ny_pos = y_pos + dy
            neighbour = (nx_pos, ny_pos)
            if not self._inside(neighbour):
                continue
            if neighbour in self.blocked_cells:
                continue
            result.append((neighbour, wall, opposite_wall))
        return result

    def _inside(self, cell: Coordinate) -> bool:
        """Return True if a cell is inside the maze."""
        x_pos, y_pos = cell
        return 0 <= x_pos < self.width and 0 <= y_pos < self.height

    def _remove_wall(
        self,
        first: Coordinate,
        second: Coordinate,
        first_wall: int,
        second_wall: int,
    ) -> None:
        """Open matching walls between two neighbouring cells."""
        fx_pos, fy_pos = first
        sx_pos, sy_pos = second
        self.grid[fy_pos][fx_pos] &= ~first_wall
        self.grid[sy_pos][sx_pos] &= ~second_wall

    def _add_extra_openings(self) -> None:
        """Open a few extra walls to create loops for non-perfect mazes."""
        attempts = max(1, (self.width * self.height) // 8)
        for _ in range(attempts):
            x_pos = self.rng.randrange(self.width)
            y_pos = self.rng.randrange(self.height)
            current = (x_pos, y_pos)
            if current in self.blocked_cells:
                continue
            neighbours = self._neighbours(current)
            if not neighbours:
                continue
            next_cell, wall, opposite_wall = self.rng.choice(neighbours)
            self._remove_wall(current, next_cell, wall, opposite_wall)

    def _keep_external_borders_closed(self) -> None:
        """Force outside borders to remain closed."""
        for x_pos in range(self.width):
            self.grid[0][x_pos] |= NORTH
            self.grid[self.height - 1][x_pos] |= SOUTH
        for y_pos in range(self.height):
            self.grid[y_pos][0] |= WEST
            self.grid[y_pos][self.width - 1] |= EAST

    def _make_42_pattern(self) -> Set[Coordinate]:
        """Reserve fully closed cells that draw a small visible 42 pattern."""
        pattern = (
            "X00X0XXX",
            "X00X000X",
            "X00X000X",
            "XXXX0XXX",
            "000X0X00",
            "000X0X00",
            "000X0XXX",
        )
        pattern_width = len(pattern[0])
        pattern_height = len(pattern)
        margin = 2
        if self.width < pattern_width + margin or self.height < pattern_height + margin:
            self.warning = "Maze too small for the 42 pattern; pattern was omitted."
            return set()

        start_x = max(1, (self.width - pattern_width) // 2)
        start_y = max(1, (self.height - pattern_height) // 2)
        blocked: Set[Coordinate] = set()
        for row_index, row in enumerate(pattern):
            for col_index, value in enumerate(row):
                if value == "X":
                    cell = (start_x + col_index, start_y + row_index)
                    if cell not in {self.entry, self.exit}:
                        blocked.add(cell)
        for x_pos, y_pos in blocked:
            self.grid[y_pos][x_pos] = ALL_WALLS
        return blocked


def wall_is_open(cell_value: int, wall: int) -> bool:
    """Return True if a wall is open."""
    return (cell_value & wall) == 0


def opposite_directions() -> Dict[str, str]:
    """Return opposite direction letters."""
    return {"N": "S", "S": "N", "E": "W", "W": "E"}
