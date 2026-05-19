# Requirements Document

## Introduction

A Python command-line implementation of Conway's Game of Life. The program renders the simulation directly in the terminal using ASCII/block characters, advances through generations automatically, and lets the user configure the board size, speed, and starting pattern via CLI arguments. The goal is a clean, beginner-friendly codebase with no mandatory external dependencies.

## Glossary

- **Game**: The Conway's Game of Life simulation program.
- **Board**: The two-dimensional grid of cells on which the simulation runs.
- **Cell**: A single position on the Board; it is either alive or dead.
- **Generation**: One discrete time-step of the simulation, produced by applying the survival rules to every Cell simultaneously.
- **Neighbour**: Any of the up-to-eight Cells orthogonally or diagonally adjacent to a given Cell.
- **Pattern**: A named, pre-defined initial arrangement of live Cells (e.g. Glider).
- **Glider**: A built-in Pattern consisting of five live Cells that moves diagonally across the Board.
- **Renderer**: The component responsible for drawing the current Board state to the terminal.
- **CLI**: The command-line interface through which the user configures and starts the Game.
- **Colour_Mode**: An optional display mode in which the Renderer uses ANSI escape codes to colour live and dead Cells.

---

## Requirements

### Requirement 1: Conway's Game of Life Rules

**User Story:** As a player, I want the simulation to follow the standard Conway's Game of Life rules, so that the game behaves as expected.

#### Acceptance Criteria

1. WHEN a Generation is computed, THE Game SHALL apply the following rule: any live Cell with fewer than 2 live Neighbours dies.
2. WHEN a Generation is computed, THE Game SHALL apply the following rule: any live Cell with exactly 2 or 3 live Neighbours survives.
3. WHEN a Generation is computed, THE Game SHALL apply the following rule: any live Cell with more than 3 live Neighbours dies.
4. WHEN a Generation is computed, THE Game SHALL apply the following rule: any dead Cell with exactly 3 live Neighbours becomes alive.
5. WHEN a Generation is computed, THE Game SHALL apply all four rules simultaneously to every Cell before updating the Board.
6. THE Game SHALL treat Cells outside the Board boundary as permanently dead (fixed boundary).

---

### Requirement 2: Terminal Rendering

**User Story:** As a player, I want each Generation displayed clearly in the terminal, so that I can watch the simulation evolve.

#### Acceptance Criteria

1. WHEN a Generation is ready to display, THE Renderer SHALL draw the complete Board state to the terminal using ASCII or Unicode block characters.
2. THE Renderer SHALL represent a live Cell with a visually distinct character (e.g. `█` or `#`).
3. THE Renderer SHALL represent a dead Cell with a visually distinct character (e.g. a space or `.`).
4. WHEN a new Generation is displayed, THE Renderer SHALL overwrite the previous Generation in-place so the Board does not scroll.
5. THE Renderer SHALL display the current generation number alongside the Board.
6. WHERE Colour_Mode is enabled, THE Renderer SHALL use ANSI escape codes to colour live and dead Cells.
7. WHERE Colour_Mode is disabled or the terminal does not support ANSI codes, THE Renderer SHALL fall back to plain character output without error.

---

### Requirement 3: Starting Patterns

**User Story:** As a player, I want to choose between a random board and built-in patterns, so that I can explore different starting configurations.

#### Acceptance Criteria

1. WHEN the user selects random mode, THE Game SHALL initialise the Board with each Cell independently set to alive with a probability of approximately 30%.
2. WHEN the user selects the Glider pattern, THE Game SHALL place a standard five-cell Glider in the upper-left region of the Board.
3. THE Game SHALL support at least one additional built-in Pattern beyond the Glider (e.g. Blinker or Beacon).
4. IF the user specifies an unrecognised pattern name, THEN THE CLI SHALL print a descriptive error message listing the available pattern names and exit with a non-zero status code.

---

### Requirement 4: CLI Configuration

**User Story:** As a player, I want to configure the simulation from the command line, so that I can adjust it to my preferences without editing source code.

#### Acceptance Criteria

1. THE CLI SHALL accept a `--width` integer argument that sets the number of columns on the Board.
2. THE CLI SHALL accept a `--height` integer argument that sets the number of rows on the Board.
3. THE CLI SHALL accept a `--delay` numeric argument (in seconds) that sets the pause between Generations.
4. THE CLI SHALL accept a `--pattern` string argument that selects the starting Pattern or `random`.
5. THE CLI SHALL accept a `--color` / `--no-color` flag pair that enables or disables Colour_Mode.
6. THE CLI SHALL provide sensible defaults: width=40, height=20, delay=0.1 seconds, pattern=random, colour auto-detected.
7. IF the user provides `--width` or `--height` with a value less than 1, THEN THE CLI SHALL print a descriptive error message and exit with a non-zero status code.
8. IF the user provides `--delay` with a negative value, THEN THE CLI SHALL print a descriptive error message and exit with a non-zero status code.
9. THE CLI SHALL display a help message when invoked with `--help` or `-h`.

---

### Requirement 5: Graceful Exit

**User Story:** As a player, I want a clean way to quit the simulation, so that my terminal is left in a usable state.

#### Acceptance Criteria

1. WHEN the user presses Ctrl+C, THE Game SHALL catch the keyboard interrupt and exit cleanly.
2. WHEN the Game exits for any reason, THE Renderer SHALL restore normal terminal output (cursor visible, no stray ANSI codes).
3. WHEN the Game exits cleanly, THE Game SHALL print a short farewell message to the terminal.

---

### Requirement 6: No External Runtime Dependencies

**User Story:** As a learner, I want to run the program without installing third-party packages, so that setup is simple.

#### Acceptance Criteria

1. THE Game SHALL run using only the Python standard library (Python 3.8 or later).
2. WHERE a dependency on a third-party package would provide a significant benefit (e.g. `colorama` for cross-platform colour on Windows), THE CLI SHALL treat that package as optional and fall back gracefully when it is not installed.

---

### Requirement 7: README Documentation

**User Story:** As a learner, I want a short README explaining how to run the program and what the rules are, so that I can get started quickly.

#### Acceptance Criteria

1. THE Game SHALL include a `README.md` file at the project root.
2. THE README SHALL explain how to run the program, including example CLI invocations.
3. THE README SHALL list all available CLI arguments and their defaults.
4. THE README SHALL describe the four Conway's Game of Life survival rules in plain language.
5. THE README SHALL list all built-in Patterns and describe each one briefly.
