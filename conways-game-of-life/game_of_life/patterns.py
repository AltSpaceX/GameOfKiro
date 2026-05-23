# patterns.py — Built-in pattern definitions

from __future__ import annotations

from typing import Callable, Dict, Set, Tuple

from game_of_life.board import Board, random_board


def _within_bounds(cells: Set[Tuple[int, int]], width: int, height: int) -> Board:
    """Return only cells that fit on the requested board."""
    return frozenset(
        (row, col)
        for row, col in cells
        if 0 <= row < height and 0 <= col < width
    )


def glider_pattern(width: int, height: int) -> Board:
    """Standard 5-cell glider placed in the upper-left region.

    Cell offsets (row, col) relative to (0, 0):
        (0,1), (1,2), (2,0), (2,1), (2,2)
    """
    cells = {
        (0, 1),
        (1, 2),
        (2, 0),
        (2, 1),
        (2, 2),
    }
    return _within_bounds(cells, width, height)


def blinker_pattern(width: int, height: int) -> Board:
    """3-cell horizontal blinker placed near the centre."""
    r = height // 2
    c = width // 2
    cells = {
        (r, c - 1),
        (r, c),
        (r, c + 1),
    }
    return _within_bounds(cells, width, height)


def beacon_pattern(width: int, height: int) -> Board:
    """Beacon (period-2 oscillator) placed near the centre.

    Two 2×2 blocks overlapping at a corner:
        (height//2 - 1, width//2 - 1), (height//2 - 1, width//2),
        (height//2,     width//2 - 1),
        (height//2 + 1, width//2 + 2), (height//2 + 2, width//2 + 1),
        (height//2 + 2, width//2 + 2)
    """
    r = height // 2
    c = width // 2
    cells = {
        (r - 1, c - 1),
        (r - 1, c),
        (r,     c - 1),
        (r + 1, c + 2),
        (r + 2, c + 1),
        (r + 2, c + 2),
    }
    return _within_bounds(cells, width, height)


PATTERNS: Dict[str, Callable[[int, int], Board]] = {
    "random": random_board,
    "glider": glider_pattern,
    "blinker": blinker_pattern,
    "beacon": beacon_pattern,
}


def get_pattern(name: str, width: int, height: int) -> Board:
    """Look up and instantiate a pattern by name.

    Raises ValueError with available names if name is unrecognised.
    """
    if name not in PATTERNS:
        available = ", ".join(sorted(PATTERNS.keys()))
        raise ValueError(
            f"Unknown pattern {name!r}. Available patterns: {available}"
        )
    return PATTERNS[name](width, height)
