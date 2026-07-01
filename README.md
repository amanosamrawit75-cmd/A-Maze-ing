*This project has been created as part of the 42 curriculum by <samano>, <halakhal>.*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator. It reads a configuration file, generates a maze, finds the shortest path from the entry to the exit, writes the result to a text file using hexadecimal wall encoding, and displays the maze in the terminal.

The maze is represented as a grid of cells. Each cell stores its closed walls using bits:

| Wall | Value |
| --- | ---: |
| North | 1 |
| East | 2 |
| South | 4 |
| West | 8 |

For example, a fully closed cell has all four walls closed: `1 + 2 + 4 + 8 = 15`, which is `F` in hexadecimal.

## Instructions

Install dependencies:

```bash
make install
```

Run the project:

```bash
make run
```

Or run it directly:

```bash
python3 a_maze_ing.py config.txt
```

Run interactive mode:

```bash
make interactive
```

Interactive commands:

```text
r = regenerate maze
p = show/hide path
c = change wall colour
q = quit
```

Clean temporary files:

```bash
make clean
```

Run linting and type checking:

```bash
make lint
```

Run tests:

```bash
make test
```

Build the reusable package:

```bash
make build
```

## Config file format

The config file uses one `KEY=VALUE` pair per line. Empty lines are ignored. Lines starting with `#` are comments.

Example:

```text
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

Required keys:

| Key | Meaning | Example |
| --- | --- | --- |
| WIDTH | Number of cells horizontally | `WIDTH=20` |
| HEIGHT | Number of cells vertically | `HEIGHT=15` |
| ENTRY | Start coordinate | `ENTRY=0,0` |
| EXIT | End coordinate | `EXIT=19,14` |
| OUTPUT_FILE | File where the maze is saved | `OUTPUT_FILE=maze.txt` |
| PERFECT | Whether the maze should have one unique path | `PERFECT=True` |

Optional key:

| Key | Meaning | Example |
| --- | --- | --- |
| SEED | Random seed for reproducibility | `SEED=42` |

## Maze generation algorithm

The project uses recursive backtracking, also known as depth-first search maze generation.

Process:

1. Start from one cell.
2. Mark it as visited.
3. Choose a random unvisited neighbour.
4. Remove the wall between the current cell and the chosen neighbour.
5. Move to that neighbour.
6. If there are no unvisited neighbours, backtrack.
7. Continue until all accessible cells are visited.

## Why this algorithm was chosen

Recursive backtracking was chosen because it is simple to explain, reliable, and naturally creates a perfect maze. A perfect maze has exactly one path between any two reachable cells.

## Shortest path

The shortest path is found using breadth-first search. BFS is appropriate because every move in the maze has the same cost, so the first time BFS reaches the exit, it has found the shortest path.

The saved path uses these letters:

```text
N = North
E = East
S = South
W = West
```

## Output file format

The output file contains the maze rows first. Each cell is one hexadecimal digit. After an empty line, the file contains the entry coordinate, the exit coordinate, and the shortest path.

Example:

```text
9A315
C4263
8B652

0,0
4,2
EESSWNE
```

## Visual representation

The project currently supports terminal ASCII rendering. The rendering shows:

- walls
- entry cell marked with `S`
- exit cell marked with `E`
- shortest path marked with `*`
- the 42 pattern marked with `###` cells when the maze size allows it

## Reusable code

The reusable maze generator is exposed through the `mazegen` package.

Example:

```python
from mazegen import MazeGenerator, shortest_path

generator = MazeGenerator(width=20, height=15, seed=42)
grid = generator.generate()
path = shortest_path(grid, (0, 0), (19, 14), generator.get_blocked_cells())
```

The main reusable class is `MazeGenerator`. It can be used in another project without running `a_maze_ing.py`.

## Team and project management

Suggested roles:

- Member 1: config parser and validation
- Member 2: maze generation and wall consistency
- Member 3: shortest path solver and output file writer
- Member 4: terminal rendering, README, and tests

Initial planning:

1. Understand the subject and output format.
2. Build the config parser.
3. Build the maze data structure.
4. Generate a perfect maze.
5. Add path solving.
6. Write the output file.
7. Add visual rendering and interaction.
8. Add the reusable package.
9. Test and clean the code.

What worked well:

- Keeping maze generation separate from display and file writing made the code easier to test.
- Using bit values for walls matched the required hexadecimal output format.

What could be improved:

- More visual display options could be added.
- More generation algorithms could be supported as bonuses.
- The 42 pattern placement could be made more flexible.

Tools used:

- Python 3.10+
- flake8
- mypy
- pytest
- setuptools/build

## AI usage

AI was used to help understand the subject, plan the project structure, explain maze generation concepts, and improve documentation clarity. The team is responsible for reviewing, testing, and understanding all submitted code.

## Resources

- Python documentation: file handling, dataclasses, typing, pathlib
- Python `random` module documentation
- Python `collections.deque` documentation for BFS
- Maze generation references about recursive backtracking and depth-first search
- Graph traversal references for breadth-first search
