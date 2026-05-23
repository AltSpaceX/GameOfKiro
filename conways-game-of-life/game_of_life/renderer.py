# renderer.py — Terminal rendering

from __future__ import annotations

import sys
from typing import List

from game_of_life.board import Board

LIVE_CHAR = "█"
DEAD_CHAR = " "

# ANSI escape sequences
_HIDE_CURSOR = "\033[?25l"
_SHOW_CURSOR = "\033[?25h"
_HOME = "\033[H"
_GREEN = "\033[32m"
_DIM = "\033[2m"
_RESET = "\033[0m"


def setup_terminal() -> None:
    """Hide cursor and prepare terminal for in-place rendering."""
    sys.stdout.write(_HIDE_CURSOR)
    sys.stdout.flush()


def restore_terminal() -> None:
    """Show cursor and clear any residual ANSI state."""
    sys.stdout.write(_RESET + _SHOW_CURSOR)
    sys.stdout.flush()


def render(
    board: Board,
    width: int,
    height: int,
    generation: int,
    color: bool,
) -> None:
    """Draw the complete board state and generation counter in-place.

    Moves to the home position and redraws all width × height cells row by
    row, then prints the generation counter. Output is built as a single
    string and written to sys.stdout in one call for efficiency.
    """
    parts: List[str] = [_HOME]

    for row in range(height):
        for col in range(width):
            alive = (row, col) in board
            if color:
                if alive:
                    parts.append(_GREEN + LIVE_CHAR + _RESET)
                else:
                    parts.append(_DIM + DEAD_CHAR + _RESET)
            else:
                parts.append(LIVE_CHAR if alive else DEAD_CHAR)
        parts.append("\n")

    parts.append(f"Generation: {generation}\n")

    sys.stdout.write("".join(parts))
    sys.stdout.flush()
