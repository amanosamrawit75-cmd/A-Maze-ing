"""Tests for configuration parsing."""

from pathlib import Path

from maze.config import parse_config


def test_parse_config(tmp_path: Path) -> None:
    """Config parser should read all required values."""
    config_file = tmp_path / "config.txt"
    config_file.write_text(
        "WIDTH=5\n"
        "HEIGHT=4\n"
        "ENTRY=0,0\n"
        "EXIT=4,3\n"
        "OUTPUT_FILE=maze.txt\n"
        "PERFECT=True\n"
        "SEED=7\n",
        encoding="utf-8",
    )
    config = parse_config(str(config_file))
    assert config.width == 5
    assert config.height == 4
    assert config.entry == (0, 0)
    assert config.exit == (4, 3)
    assert config.perfect is True
    assert config.seed == 7
