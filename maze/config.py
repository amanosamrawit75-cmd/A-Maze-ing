"""Configuration parser for the A-Maze-ing project."""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Optional

from maze.models import Coordinate, MazeConfig

MANDATORY_KEYS = {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}


class ConfigError(ValueError):
    """Raised when the configuration file is invalid."""


def _parse_int(value: str, key: str) -> int:
    """Parse a positive integer config value."""
    try:
        number = int(value)
    except ValueError as exc:
        raise ConfigError(f"{key} must be an integer.") from exc
    if number <= 0:
        raise ConfigError(f"{key} must be greater than 0.")
    return number


def _parse_bool(value: str) -> bool:
    """Parse a boolean config value."""
    normalized = value.strip().lower()
    if normalized in {"true", "1", "yes", "y"}:
        return True
    if normalized in {"false", "0", "no", "n"}:
        return False
    raise ConfigError("PERFECT must be True or False.")


def _parse_coordinate(value: str, key: str) -> Coordinate:
    """Parse an x,y coordinate."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(f"{key} must be written as x,y.")
    try:
        x_pos = int(parts[0].strip())
        y_pos = int(parts[1].strip())
    except ValueError as exc:
        raise ConfigError(f"{key} must contain integer coordinates.") from exc
    return x_pos, y_pos


def _parse_seed(value: Optional[str]) -> Optional[int]:
    """Parse an optional seed."""
    if value is None or value == "":
        return None
    try:
        return int(value)
    except ValueError as exc:
        raise ConfigError("SEED must be an integer when provided.") from exc


def _inside_bounds(point: Coordinate, width: int, height: int) -> bool:
    """Return True when a coordinate is inside the maze."""
    x_pos, y_pos = point
    return 0 <= x_pos < width and 0 <= y_pos < height


def _read_key_values(path: Path) -> Dict[str, str]:
    """Read KEY=VALUE pairs from a config file."""
    values: Dict[str, str] = {}
    try:
        with path.open("r", encoding="utf-8") as file:
            for line_number, raw_line in enumerate(file, start=1):
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    raise ConfigError(
                        f"Line {line_number}: expected KEY=VALUE format."
                    )
                key, value = line.split("=", 1)
                key = key.strip().upper()
                value = value.strip()
                if not key:
                    raise ConfigError(f"Line {line_number}: empty key is invalid.")
                values[key] = value
    except FileNotFoundError as exc:
        raise ConfigError(f"Configuration file not found: {path}") from exc
    except OSError as exc:
        raise ConfigError(f"Could not read configuration file: {exc}") from exc
    return values


def parse_config(filename: str) -> MazeConfig:
    """Parse and validate a configuration file.

    Args:
        filename: Path to the config file.

    Returns:
        A validated MazeConfig instance.

    Raises:
        ConfigError: If the file is missing or contains invalid values.
    """
    values = _read_key_values(Path(filename))
    missing = sorted(MANDATORY_KEYS - set(values))
    if missing:
        raise ConfigError(f"Missing mandatory key(s): {', '.join(missing)}.")

    width = _parse_int(values["WIDTH"], "WIDTH")
    height = _parse_int(values["HEIGHT"], "HEIGHT")
    entry = _parse_coordinate(values["ENTRY"], "ENTRY")
    exit_cell = _parse_coordinate(values["EXIT"], "EXIT")
    output_file = values["OUTPUT_FILE"]
    perfect = _parse_bool(values["PERFECT"])
    seed = _parse_seed(values.get("SEED"))

    if not output_file:
        raise ConfigError("OUTPUT_FILE cannot be empty.")
    if not _inside_bounds(entry, width, height):
        raise ConfigError("ENTRY must be inside the maze bounds.")
    if not _inside_bounds(exit_cell, width, height):
        raise ConfigError("EXIT must be inside the maze bounds.")
    if entry == exit_cell:
        raise ConfigError("ENTRY and EXIT must be different.")

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_cell,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
    )
