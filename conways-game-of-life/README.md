# Conway's Game of Life

A small Python command-line version of Conway's Game of Life. It runs in the
terminal, uses only the Python standard library at runtime, and renders the
board with plain text or optional ANSI color.

## Run

From this directory:

```bash
python3 -m game_of_life
```

Stop the simulation with `Ctrl+C`.

Some useful examples:

```bash
python3 -m game_of_life --pattern glider
python3 -m game_of_life --width 60 --height 25 --delay 0.05
python3 -m game_of_life --pattern blinker --no-color
python3 -m game_of_life --pattern beacon --generations 20
```

If you install the package, the script entry point is also available:

```bash
game-of-life --pattern glider
```

## CLI Options

| Option | Default | Description |
| --- | --- | --- |
| `--width` | `40` | Number of board columns. Must be at least 1. |
| `--height` | `20` | Number of board rows. Must be at least 1. |
| `--delay` | `0.1` | Seconds to wait between generations. Must be 0 or greater. |
| `--pattern` | `random` | Starting board: `random`, `glider`, `blinker`, or `beacon`. |
| `--color` | auto | Force ANSI color output. |
| `--no-color` | auto | Disable ANSI color output. |
| `--generations` | none | Stop after a fixed number of generations. By default, run until `Ctrl+C`. |
| `--help`, `-h` | | Show help. |

Color is auto-detected. It is disabled when output is not a terminal or when
the `NO_COLOR` environment variable is set. On Windows, optional `colorama`
support is used if installed, but it is not required.

## Patterns

`random`: each cell starts alive with about a 30% chance.

`glider`: a five-cell pattern placed in the upper-left area. On a large enough
board it moves diagonally over time.

`blinker`: a three-cell oscillator near the center of the board.

`beacon`: a period-2 oscillator near the center of the board.

On very small boards, built-in patterns are clipped so cells outside the board
are treated as dead.

## Rules

Each generation is computed from the previous board all at once:

1. A live cell with fewer than 2 live neighbours dies.
2. A live cell with 2 or 3 live neighbours survives.
3. A live cell with more than 3 live neighbours dies.
4. A dead cell with exactly 3 live neighbours becomes alive.

Cells outside the board are always treated as dead.

## Development

The game itself has no third-party runtime dependencies. The tests use
Hypothesis:

```bash
python3 -m pip install -r requirements-dev.txt
pytest
```
