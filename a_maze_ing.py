from __future__ import annotations

import sys
from typing import List, Optional, Tuple

from maze.config import ConfigError, parse_config
from maze.generator import MazeGenerationError, MazeGenerator
from maze.models import MazeConfig
from maze.renderer import MazeRenderer
from maze.solver import MazeSolveError, shortest_path
from maze.writer import MazeWriteError, write_output_file


class ApplicationError(RuntimeError):
    """Application-level error."""


def run_pipeline(
    generator: MazeGenerator, config: MazeConfig
) -> Tuple[List[List[int]], str]:
    grid = generator.generate()

    warning = generator.get_warning()
    if warning:
        print(f"Warning: {warning}")

    solution = shortest_path(
        grid,
        config.entry,
        config.exit,
        generator.get_blocked_cells(),
    )

    write_output_file(
        grid,
        config.output_file,
        config.entry,
        config.exit,
        solution,
    )

    return grid, solution


def build_once(config_filename: str, show_visual: bool = True) -> None:
    config = parse_config(config_filename)

    generator = MazeGenerator(
        width=config.width,
        height=config.height,
        seed=config.seed,
        entry=config.entry,
        exit_cell=config.exit,
        perfect=config.perfect,
    )

    grid, solution = run_pipeline(generator, config)

    print(f"Maze generated successfully: {config.output_file}")
    print(f"Shortest path length: {len(solution)}")

    if show_visual:
        renderer = MazeRenderer()
        print(
            renderer.render(
                grid,
                config.entry,
                config.exit,
                solution,
                generator.get_blocked_cells(),
            )
        )


def interactive_mode(config_filename: str) -> None:
    config = parse_config(config_filename)
    seed = config.seed

    renderer = MazeRenderer()
    show_path = True

    while True:
        if seed is not None:
            seed += 1

        generator = MazeGenerator(
            width=config.width,
            height=config.height,
            seed=seed,
            entry=config.entry,
            exit_cell=config.exit,
            perfect=config.perfect,
        )

        grid, solution = run_pipeline(generator, config)

        print(
            renderer.render(
                grid,
                config.entry,
                config.exit,
                solution if show_path else None,
                generator.get_blocked_cells(),
            )
        )

        command = input(
            "Command [r=regenerate, p=path, c=colour, q=quit]: "
        ).strip().lower()

        if command == "q":
            break
        elif command == "p":
            show_path = not show_path
        elif command == "c":
            colour = input(
                "Colour [white, green, yellow, blue, magenta]: "
            ).strip().lower()
            renderer.set_wall_colour(colour)
        elif command == "r":
            continue
        else:
            print("Unknown command.")


def main(argv: Optional[List[str]] = None) -> int:
    args = argv if argv is not None else sys.argv[1:]

    try:
        if len(args) not in {1, 2}:
            msg = "Usage: python3 a_maze_ing.py config.txt [--interactive]"
            raise ApplicationError(msg)

        if len(args) == 2 and args[1] != "--interactive":
            raise ApplicationError("Unknown option. Use --interactive if needed.")

        if len(args) == 2:
            interactive_mode(args[0])
        else:
            build_once(args[0])

        return 0

    except (
        ApplicationError,
        ConfigError,
        MazeGenerationError,
        MazeSolveError,
        MazeWriteError,
    ) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
