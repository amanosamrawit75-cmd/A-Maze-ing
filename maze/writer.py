"""Output writer for A-Maze-ing maze files."""

from __future__ import annotations

from pathlib import Path
from typing import List

from maze.models import Coordinate


class MazeWriteError(RuntimeError):
    """Raised when the output file cannot be written."""


def write_output_file(
    grid: List[List[int]],
    output_file: str,
    entry: Coordinate,
    exit_cell: Coordinate,
    path: str,
) -> None:
    """Write the generated maze using the required project format."""
    try:
        with Path(output_file).open("w", encoding="utf-8") as file:
            for row in grid:
                file.write("".join(format(cell, "X") for cell in row))
                file.write("\n")
            file.write("\n")
            file.write(f"{entry[0]},{entry[1]}\n")
            file.write(f"{exit_cell[0]},{exit_cell[1]}\n")
            file.write(f"{path}\n")
    except OSError as exc:
        raise MazeWriteError(f"Could not write output file: {exc}") from exc
