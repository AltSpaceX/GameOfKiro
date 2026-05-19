# Design Document: Conway's Game of Life CLI

## Overview

A Python command-line implementation of Conway's Game of Life that runs entirely in the terminal. The program renders the simulation using Unicode block characters, advances through generations automatically with a configurable delay, and accepts board size, speed, and starting pattern via CLI arguments. The implementation targets Python 3.8+ and uses only the standard library, with optional support for `colorama` on Windows.

The architecture is intentionally simple and beginner-friendly: a small number of focused modules, no classes beyond what aids clarity, and straightforward data structures. The simulation loop is synchronous — compute a generation, render it, sleep, repeat — which keeps the code easy to follow.

---

## Architecture

The program is structured as a single package (`game_of_life`) with four modules and a thin entry-point script.

```
conways-game-of-life/
├── README.md
├── game_of_life/
│   ├── __init__.py
│   ├── cli.py          # Argument parsing and entry point
│   ├── board.py        # Board state and Game of Life rules
│   ├── patterns.py     # Built-in pattern definitions
│   └── renderer.py     # Terminal rendering
└── tests/
    ├── test_board.py
    ├── test_patterns.py
    ├── test_renderer.py
    └── test_cli.py
```

### High-Level Flow

```mermaid
flowchart TD
    A[User invokes CLI] --> B[cli.py: parse args & validate]
    B --> C{Valid args?}
    C -- No --> D[Print error, exit non-zero]
    C -- Yes --> E[patterns.py: build initial board]
    E --> F[renderer.py: hide cursor, clear screen]
    F --> G[Main loop]
    G --> H[renderer.py: draw board + generation number]
    H --> I[board.py: compute next generation]
    I --> J[time.sleep delay]
    J --> G
    G -- KeyboardInterrupt --> K[renderer.py: restore terminal]
    K --> L[Print farewell, exit 0]
```

---

## Components and Interfaces

### `board.py` — Game Logic

Responsible for representing board state and computing the next generation.

```python
# Board state is a frozenset of (row, col) tuples representing live cells.
# This makes equality checks and copying trivial.
Board = frozenset[tuple[int, int]]

def count_neighbours(board: Board, row: int, col: int) -> int:
    """Return the number of live neighbours for cell (row, col)."""

def next_generation(board: Board, width: int, height: int) -> Board:
    """Apply Conway's rules and return the next board state."""

def random_board(width: int, height: int, density: float = 0.3) -> Board:
    """Return a board with each cell alive with probability `density`."""
```

The `next_generation` function is a pure function: given the same board, width, and height it always returns the same result. This makes it straightforward to test and reason about.

Boundary condition: cells outside `[0, height) × [0, width)` are treated as permanently dead. The neighbour count simply ignores out-of-bounds coordinates.

### `patterns.py` — Built-in Patterns

Defines named starting configurations as functions that return a `Board`.

```python
PATTERNS: dict[str, Callable[[int, int], Board]] = {
    "random": random_board,   # delegates to board.py
    "glider": glider_pattern,
    "blinker": blinker_pattern,
    "beacon": beacon_pattern,
}

def glider_pattern(width: int, height: int) -> Board:
    """Standard 5-cell glider placed in the upper-left region."""

def blinker_pattern(width: int, height: int) -> Board:
    """3-cell horizontal blinker placed near the centre."""

def beacon_pattern(width: int, height: int) -> Board:
    """4-cell beacon (period-2 oscillator) placed near the centre."""

def get_pattern(name: str, width: int, height: int) -> Board:
    """Look up and instantiate a pattern by name.
    Raises ValueError with available names if name is unrecognised."""
```

### `renderer.py` — Terminal Rendering

Handles all terminal I/O: hiding/showing the cursor, moving to the top of the board, drawing cells, and restoring state on exit.

```python
LIVE_CHAR = "█"
DEAD_CHAR = " "

def setup_terminal() -> None:
    """Hide cursor and prepare terminal for in-place rendering."""

def restore_terminal() -> None:
    """Show cursor and clear any residual ANSI state."""

def render(
    board: Board,
    width: int,
    height: int,
    generation: int,
    color: bool,
) -> None:
    """Draw the complete board state and generation counter in-place."""
```

The renderer uses ANSI escape sequences (`\033[H` to move to home position, `\033[?25l` / `\033[?25h` to hide/show cursor). When `color=True` it wraps live cells in a green foreground code and dead cells in a dim code. When `color=False` or when ANSI is unavailable it falls back to plain characters.

Color auto-detection checks `sys.stdout.isatty()` and the `NO_COLOR` environment variable (per [no-color.org](https://no-color.org/)). On Windows, the renderer attempts to import `colorama` and calls `colorama.init()` if available; otherwise it disables color silently.

### `cli.py` — Entry Point and Argument Parsing

Uses `argparse` from the standard library.

```python
def build_parser() -> argparse.ArgumentParser:
    """Construct and return the argument parser."""

def validate_args(args: argparse.Namespace) -> None:
    """Raise SystemExit with a descriptive message for invalid arguments."""

def detect_color(args: argparse.Namespace) -> bool:
    """Resolve the effective color setting from flags and environment."""

def main() -> None:
    """Parse args, build initial board, run simulation loop."""
```

Default values: `--width 40`, `--height 20`, `--delay 0.1`, `--pattern random`, color auto-detected.

Validation rules enforced in `validate_args`:
- `--width` and `--height` must be ≥ 1
- `--delay` must be ≥ 0

---

## Data Models

### Board Representation

```python
Board = frozenset[tuple[int, int]]
```

A `Board` is a `frozenset` of `(row, col)` integer tuples. Only live cells are stored — dead cells are implicitly absent. This sparse representation is memory-efficient for typical Game of Life boards where most cells are dead, and makes the equality check for property tests trivial (`board_a == board_b`).

The board dimensions (`width`, `height`) are passed as separate integers wherever needed; they are not embedded in the `Board` type itself.

### Pattern Registry

```python
PATTERNS: dict[str, Callable[[int, int], Board]]
```

A plain dictionary mapping lowercase pattern names to factory functions. Each factory accepts `(width, height)` and returns a `Board`. This makes adding new patterns a one-line registration.

### CLI Configuration

```python
@dataclass
class Config:
    width: int          # default 40
    height: int         # default 20
    delay: float        # default 0.1
    pattern: str        # default "random"
    color: bool         # default: auto-detected
```

`Config` is constructed from the parsed `argparse.Namespace` after validation and color detection. It is passed as a single object to `main()` to avoid long argument lists.

---

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system — essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Underpopulation kills live cells

*For any* board and any live cell on that board with fewer than 2 live neighbours, that cell SHALL be dead in the next generation.

**Validates: Requirements 1.1**

### Property 2: Survival keeps live cells alive

*For any* board and any live cell on that board with exactly 2 or 3 live neighbours, that cell SHALL be alive in the next generation.

**Validates: Requirements 1.2**

### Property 3: Overpopulation kills live cells

*For any* board and any live cell on that board with more than 3 live neighbours, that cell SHALL be dead in the next generation.

**Validates: Requirements 1.3**

### Property 4: Reproduction creates live cells

*For any* board and any dead cell on that board with exactly 3 live neighbours, that cell SHALL be alive in the next generation.

**Validates: Requirements 1.4**

### Property 5: Simultaneous rule application

*For any* board, the next generation SHALL be computed from the original board state — no cell's new state SHALL depend on another cell's updated state within the same generation step.

**Validates: Requirements 1.5**

### Property 6: Fixed boundary — out-of-bounds cells are always dead

*For any* board and any coordinate outside `[0, height) × [0, width)`, that coordinate SHALL never appear as a live cell in any generation.

**Validates: Requirements 1.6**

### Property 7: Random board density

*For any* width and height, a randomly generated board SHALL have a live-cell density within a reasonable statistical range of the target density (approximately 30%).

**Validates: Requirements 3.1**

### Property 8: Renderer includes generation number

*For any* board state and generation number, the rendered output string SHALL contain the generation number.

**Validates: Requirements 2.5**

### Property 9: Renderer represents every cell

*For any* board, width, and height, the rendered output SHALL contain exactly `width × height` cell characters (live or dead), one per grid position.

**Validates: Requirements 2.1, 2.2, 2.3**

### Property 10: Invalid pattern name produces error

*For any* unrecognised pattern name string, `get_pattern` SHALL raise a `ValueError` whose message lists all available pattern names.

**Validates: Requirements 3.4**

### Property 11: CLI rejects non-positive dimensions

*For any* `--width` or `--height` value less than 1, the CLI SHALL exit with a non-zero status code and print a descriptive error message.

**Validates: Requirements 4.7**

### Property 12: CLI rejects negative delay

*For any* `--delay` value less than 0, the CLI SHALL exit with a non-zero status code and print a descriptive error message.

**Validates: Requirements 4.8**

---

## Error Handling

| Scenario | Handling |
|---|---|
| Unrecognised `--pattern` name | `get_pattern` raises `ValueError`; `cli.py` catches it, prints available names, exits with code 1 |
| `--width` or `--height` < 1 | `validate_args` calls `parser.error(...)`, which prints a message and exits with code 2 (argparse default) |
| `--delay` < 0 | Same as above |
| `KeyboardInterrupt` (Ctrl+C) | Main loop catches it, calls `restore_terminal()`, prints farewell, exits with code 0 |
| ANSI not supported | `detect_color` returns `False`; renderer uses plain characters |
| `colorama` not installed on Windows | `try/except ImportError` in renderer; color silently disabled |
| Any unexpected exception | Propagates naturally; `restore_terminal()` is called via `try/finally` in `main()` to ensure the cursor is always restored |

The `main()` function wraps the simulation loop in a `try/finally` block so `restore_terminal()` is guaranteed to run even on unexpected errors.

---

## Testing Strategy

### Unit Tests (example-based)

- `test_board.py`: concrete examples for each of the four Game of Life rules, boundary behaviour, and the empty board edge case.
- `test_patterns.py`: verify each built-in pattern produces the correct live cells; verify `get_pattern` raises `ValueError` for unknown names.
- `test_renderer.py`: verify rendered output contains the generation number; verify live/dead characters appear; verify color codes present/absent based on flag.
- `test_cli.py`: verify `--help` exits 0; verify invalid width/height/delay exit non-zero; verify defaults are applied correctly.

### Property-Based Tests

Property-based tests use [Hypothesis](https://hypothesis.readthedocs.io/) (installable as a dev dependency; not required to run the game itself).

Each test runs a minimum of 100 iterations.

| Property | Test description |
|---|---|
| **P1–P4** (rules) | Generate random boards and random cell coordinates; verify each rule holds for that cell after `next_generation` |
| **P5** (simultaneous) | Generate a board; compute next gen; verify result equals computing from a snapshot, not from a mutated intermediate |
| **P6** (boundary) | Generate boards with arbitrary dimensions; verify no cell in the result has coordinates outside bounds |
| **P7** (density) | Generate random width/height; verify live-cell count is within 3 standard deviations of expected (binomial distribution) |
| **P8** (gen number in render) | Generate arbitrary board + generation number; verify rendered string contains the number |
| **P9** (cell count in render) | Generate arbitrary board + dimensions; verify rendered output has correct cell count |
| **P10** (invalid pattern) | Generate arbitrary non-pattern strings; verify `ValueError` is raised |
| **P11–P12** (CLI validation) | Generate out-of-range integers/floats; verify CLI exits non-zero |

Tag format for each test: `# Feature: conways-game-of-life, Property N: <property_text>`

**Note on P1–P4 consolidation**: The four survival rules can be tested with a single parametrised property that generates a cell, counts its neighbours, and asserts the correct outcome — reducing four tests to one comprehensive rule-correctness property.

### Integration / Smoke Tests

- Smoke: run `python -m game_of_life --help` and verify exit code 0.
- Integration: run one generation of the glider pattern on a 10×10 board and verify the known next state matches the expected glider position.
