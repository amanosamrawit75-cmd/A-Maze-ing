"""Terminal renderer for A-Maze-ing."""

from __future__ import annotations

from typing import Dict, List, Optional, Set

from maze.generator import EAST, SOUTH, wall_is_open
from maze.models import Coordinate
from maze.solver import path_coordinates

WALL_COLOURS: Dict[str, str] = {
    "white": "\033[97m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "blue": "\033[94m",
    "magenta": "\033[95m",
}
RESET = "\033[0m"
PATH_COLOUR = "\033[96m"
PATTERN_COLOUR = "\033[91m"


class MazeRenderer:
    """Render a maze in the terminal."""

    def __init__(self, wall_colour: str = "white") -> None:
        """Create a renderer with a selected wall colour."""
        self.wall_colour = wall_colour if wall_colour in WALL_COLOURS else "white"

    def set_wall_colour(self, colour: str) -> None:
        """Change the wall colour if supported."""
        if colour in WALL_COLOURS:
            self.wall_colour = colour

    def render(
        self,
        grid: List[List[int]],
        entry: Coordinate,
        exit_cell: Coordinate,
        path: Optional[str] = None,
        blocked_cells: Optional[Set[Coordinate]] = None,
    ) -> str:
        """Return an ASCII rendering of the maze."""
        blocked = blocked_cells or set()
        path_cells = path_coordinates(entry, path) if path else set()
        height = len(grid)
        width = len(grid[0]) if height else 0
        wall = WALL_COLOURS[self.wall_colour]
        lines: List[str] = []

        top_line = wall + "+" + "---+" * width + RESET
        lines.append(top_line)
        for y_pos in range(height):
            body = wall + "|" + RESET
            bottom = wall + "+" + RESET
            for x_pos in range(width):
                cell = (x_pos, y_pos)
                cell_content = self._cell_content(
                    cell, entry, exit_cell, path_cells, blocked)
                body += cell_content
                east_open = wall_is_open(grid[y_pos][x_pos], EAST)
                body += wall + ("|" if not east_open else " ")
                body += RESET
                south_open = wall_is_open(grid[y_pos][x_pos], SOUTH)
                bottom += wall + ("---" if not south_open else "   ")
                bottom += "+" + RESET
            lines.append(body)
            lines.append(bottom)
        return "\n".join(lines)

    def _cell_content(
        self,
        cell: Coordinate,
        entry: Coordinate,
        exit_cell: Coordinate,
        path_cells: Set[Coordinate],
        blocked_cells: Set[Coordinate],
    ) -> str:
        """Return the visual content inside a cell."""
        if cell == entry:
            return " S "
        if cell == exit_cell:
            return " E "
        if cell in blocked_cells:
            return "###"
        if cell in path_cells:
            return f"{PATH_COLOUR} * {RESET}"
        return "   "


def render_plain_grid(grid: List[List[int]]) -> str:
    """Return the hexadecimal version of a grid for debugging."""
    return "\n".join("".join(format(cell, "X") for cell in row) for row in grid)
