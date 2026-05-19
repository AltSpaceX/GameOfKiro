# Implementation Plan: Conway's Game of Life CLI

## Overview

Implement a Python CLI application for Conway's Game of Life using only the standard library. The implementation follows the four-module package structure (`board.py`, `patterns.py`, `renderer.py`, `cli.py`) with a `frozenset`-based board representation. Property-based tests use Hypothesis and are placed close to the code they validate.

## Tasks

- [x] 1. Set up project structure and testing framework
  - Create the `conways-game-of-life/` directory layout with `game_of_life/` package and `tests/` directory
  - Create `game_of_life/__init__.py` (empty or minimal)
  - Create empty placeholder files: `game_of_life/board.py`, `game_of_life/patterns.py`, `game_of_life/renderer.py`, `game_of_life/cli.py`
  - Create empty test files: `tests/test_board.py`, `tests/test_patterns.py`, `tests/test_renderer.py`, `tests/test_cli.py`
  - Add `pyproject.toml` or `setup.cfg` with a `[project.scripts]` entry pointing to `game_of_life.cli:main`
  - Add `requirements-dev.txt` listing `hypothesis` as the only dev dependency
  - _Requirements: 6.1, 6.2_

- [x] 2. Implement board logic (`board.py`)
  - [x] 2.1 Implement `count_neighbours` and `next_generation`
    - Define `Board = frozenset[tuple[int, int]]` type alias
    - Implement `count_neighbours(board, row, col)` — counts live neighbours, ignoring out-of-bounds coordinates
    - Implement `next_generation(board, width, height)` as a pure function applying all four Conway rules simultaneously; cells outside `[0, height) × [0, width)` are treated as permanently dead
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6_

  - [x] 2.2 Write unit tests for `count_neighbours` and `next_generation`
    - Test each of the four rules with concrete examples (underpopulation, survival, overpopulation, reproduction)
    - Test boundary behaviour: cells at edges and out-of-bounds coordinates never become live
    - Test the empty board edge case
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6_

  - [x] 2.3 Write property tests for Conway rules (P1–P4) and simultaneous application (P5)
    - **Property 1: Underpopulation kills live cells** — for any board and live cell with < 2 neighbours, cell is dead in next generation
    - **Property 2: Survival keeps live cells alive** — for any board and live cell with 2 or 3 neighbours, cell is alive in next generation
    - **Property 3: Overpopulation kills live cells** — for any board and live cell with > 3 neighbours, cell is dead in next generation
    - **Property 4: Reproduction creates live cells** — for any board and dead cell with exactly 3 neighbours, cell is alive in next generation
    - **Property 5: Simultaneous rule application** — next generation computed from original snapshot, not mutated intermediate state
    - Tag each test: `# Feature: conways-game-of-life, Property N: <property_text>`
    - **Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5**

  - [x] 2.4 Write property test for fixed boundary (P6)
    - **Property 6: Fixed boundary — out-of-bounds cells are always dead** — for any board and any coordinate outside `[0, height) × [0, width)`, that coordinate never appears as a live cell in any generation
    - Tag: `# Feature: conways-game-of-life, Property 6: Fixed boundary`
    - **Validates: Requirements 1.6**

  - [x] 2.5 Implement `random_board`
    - Implement `random_board(width, height, density=0.3)` — each cell independently alive with probability `density`
    - _Requirements: 3.1_

  - [x] 2.6 Write property test for random board density (P7)
    - **Property 7: Random board density** — for any width and height, live-cell count is within 3 standard deviations of expected (binomial distribution with p=0.3)
    - Tag: `# Feature: conways-game-of-life, Property 7: Random board density`
    - **Validates: Requirements 3.1**

- [x] 3. Checkpoint — ensure all board tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [x] 4. Implement patterns (`patterns.py`)
  - [x] 4.1 Implement built-in pattern functions and registry
    - Implement `glider_pattern(width, height)` — standard 5-cell glider in upper-left region
    - Implement `blinker_pattern(width, height)` — 3-cell horizontal blinker near centre
    - Implement `beacon_pattern(width, height)` — 4-cell beacon (period-2 oscillator) near centre
    - Register all patterns in `PATTERNS: dict[str, Callable[[int, int], Board]]` including `"random"` delegating to `random_board`
    - Implement `get_pattern(name, width, height)` — looks up pattern by name, raises `ValueError` with available names if unrecognised
    - _Requirements: 3.2, 3.3, 3.4_

  - [x] 4.2 Write unit tests for patterns
    - Verify each built-in pattern produces the correct live cells at known positions
    - Verify `get_pattern` raises `ValueError` for unknown names and that the error message lists available patterns
    - _Requirements: 3.2, 3.3, 3.4_

  - [x] 4.3 Write property test for invalid pattern name (P10)
    - **Property 10: Invalid pattern name produces error** — for any unrecognised pattern name string, `get_pattern` raises `ValueError` whose message lists all available pattern names
    - Tag: `# Feature: conways-game-of-life, Property 10: Invalid pattern name`
    - **Validates: Requirements 3.4**

- [~] 5. Implement terminal renderer (`renderer.py`)
  - [x] 5.1 Implement `setup_terminal`, `restore_terminal`, and `render`
    - Define `LIVE_CHAR = "█"` and `DEAD_CHAR = " "`
    - Implement `setup_terminal()` — hide cursor using `\033[?25l`, prepare for in-place rendering
    - Implement `restore_terminal()` — show cursor using `\033[?25h`, clear residual ANSI state
    - Implement `render(board, width, height, generation, color)` — move to home position with `\033[H`, draw all `width × height` cells row by row, display generation counter
    - When `color=True`, wrap live cells in green ANSI foreground and dead cells in dim code; when `color=False`, use plain characters
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7_

  - [ ] 5.2 Write unit tests for renderer
    - Verify rendered output contains the generation number
    - Verify live and dead characters appear in output
    - Verify ANSI color codes present when `color=True` and absent when `color=False`
    - _Requirements: 2.1, 2.2, 2.3, 2.5, 2.6, 2.7_

  - [~] 5.3 Write property test for generation number in render (P8)
    - **Property 8: Renderer includes generation number** — for any board state and generation number, rendered output string contains the generation number
    - Tag: `# Feature: conways-game-of-life, Property 8: Renderer includes generation number`
    - **Validates: Requirements 2.5**

  - [~] 5.4 Write property test for cell count in render (P9)
    - **Property 9: Renderer represents every cell** — for any board, width, and height, rendered output contains exactly `width × height` cell characters (live or dead), one per grid position
    - Tag: `# Feature: conways-game-of-life, Property 9: Renderer represents every cell`
    - **Validates: Requirements 2.1, 2.2, 2.3**

- [~] 6. Checkpoint — ensure all renderer tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [~] 7. Implement CLI entry point (`cli.py`)
  - [~] 7.1 Implement argument parser and `Config` dataclass
    - Define `Config` dataclass with fields: `width: int`, `height: int`, `delay: float`, `pattern: str`, `color: bool`
    - Implement `build_parser()` — add `--width` (default 40), `--height` (default 20), `--delay` (default 0.1), `--pattern` (default `"random"`), `--color`/`--no-color` flags
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 4.6, 4.9_

  - [~] 7.2 Implement `validate_args` and `detect_color`
    - Implement `validate_args(args)` — call `parser.error(...)` if `width < 1`, `height < 1`, or `delay < 0`
    - Implement `detect_color(args)` — check `--color`/`--no-color` flags, `sys.stdout.isatty()`, `NO_COLOR` env var; on Windows attempt `colorama.init()` with `try/except ImportError`
    - _Requirements: 4.5, 4.6, 4.7, 4.8, 6.2_

  - [~] 7.3 Implement `main` simulation loop
    - Implement `main()` — parse args, validate, detect color, call `get_pattern`, call `setup_terminal`, run simulation loop (`render` → `next_generation` → `time.sleep`) inside `try/finally` to guarantee `restore_terminal()` runs
    - Catch `KeyboardInterrupt` to exit cleanly with farewell message and exit code 0
    - Catch `ValueError` from `get_pattern` to print available patterns and exit with code 1
    - Wire `main` as the package entry point in `pyproject.toml`
    - _Requirements: 2.4, 3.4, 4.6, 5.1, 5.2, 5.3_

  - [~] 7.4 Write unit tests for CLI
    - Verify `--help` exits with code 0
    - Verify invalid `--width` / `--height` (< 1) exits non-zero
    - Verify invalid `--delay` (negative) exits non-zero
    - Verify defaults are applied correctly when no arguments are provided
    - _Requirements: 4.6, 4.7, 4.8, 4.9_

  - [~] 7.5 Write property test for CLI dimension validation (P11)
    - **Property 11: CLI rejects non-positive dimensions** — for any `--width` or `--height` value less than 1, CLI exits with non-zero status and prints a descriptive error message
    - Tag: `# Feature: conways-game-of-life, Property 11: CLI rejects non-positive dimensions`
    - **Validates: Requirements 4.7**

  - [~] 7.6 Write property test for CLI delay validation (P12)
    - **Property 12: CLI rejects negative delay** — for any `--delay` value less than 0, CLI exits with non-zero status and prints a descriptive error message
    - Tag: `# Feature: conways-game-of-life, Property 12: CLI rejects negative delay`
    - **Validates: Requirements 4.8**

- [~] 8. Checkpoint — ensure all CLI tests pass
  - Ensure all tests pass, ask the user if questions arise.

- [~] 9. Integration, smoke tests, and README
  - [~] 9.1 Write smoke and integration tests
    - Smoke test: run `python -m game_of_life --help` and verify exit code 0
    - Integration test: run one generation of the glider pattern on a 10×10 board and verify the known next state matches the expected glider position
    - _Requirements: 3.2, 4.9_

  - [~] 9.2 Write `README.md`
    - Include how to run the program with example CLI invocations
    - List all CLI arguments and their defaults
    - Describe the four Conway's Game of Life survival rules in plain language
    - List all built-in patterns with brief descriptions
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5_

- [~] 10. Final checkpoint — ensure all tests pass
  - Ensure all tests pass, ask the user if questions arise.

## Notes

- Tasks marked with `*` are optional and can be skipped for a faster MVP
- Each task references specific requirements for traceability
- Property tests use [Hypothesis](https://hypothesis.readthedocs.io/) (`pip install hypothesis`) — not required to run the game itself
- Each property test must be tagged with `# Feature: conways-game-of-life, Property N: <property_text>`
- The `Board` type is `frozenset[tuple[int, int]]` — only live cells are stored
- `restore_terminal()` is guaranteed to run via `try/finally` in `main()` even on unexpected errors
