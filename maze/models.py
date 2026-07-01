"""Shared data models for the A-Maze-ing project."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

Coordinate = Tuple[int, int]


@dataclass(frozen=True)
class MazeConfig:
    """Configuration values used to generate and save a maze."""

    width: int
    height: int
    entry: Coordinate
    exit: Coordinate
    output_file: str
    perfect: bool
    seed: Optional[int] = None
