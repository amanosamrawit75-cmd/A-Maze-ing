"""Reusable maze generator package for A-Maze-ing."""

from maze.generator import ALL_WALLS, EAST, NORTH, SOUTH, WEST, MazeGenerator
from maze.solver import shortest_path

__all__ = [
    "ALL_WALLS",
    "EAST",
    "NORTH",
    "SOUTH",
    "WEST",
    "MazeGenerator",
    "shortest_path",
]
