# board.py — Board state and Game of Life rules

from __future__ import annotations

from typing import FrozenSet, Set, Tuple

# A Board is a frozenset of (row, col) tuples representing live cells.
# Dead cells are implicitly absent — only live cells are stored.
Board = FrozenSet[Tuple[int, int]]


def count_neighbours(board: Board, row: int, col: int) -> int:
    """Return the number of live neighbours for cell (row, col).

    Checks all eight adjacent cells (orthogonal and diagonal).
    Out-of-bounds coordinates are simply not in the board, so they
    contribute 0 to the count automatically.
    """
    count = 0
    for dr in (-1, 0, 1):
        for dc in (-1, 0, 1):
            if dr == 0 and dc == 0:
                continue  # skip the cell itself
            if (row + dr, col + dc) in board:
                count += 1
    return count


def next_generation(board: Board, width: int, height: int) -> Board:
    """Apply Conway's rules and return the next board state.

    Rules applied simultaneously to every cell:
      1. Any live cell with fewer than 2 live neighbours dies (underpopulation).
      2. Any live cell with exactly 2 or 3 live neighbours survives.
      3. Any live cell with more than 3 live neighbours dies (overpopulation).
      4. Any dead cell with exactly 3 live neighbours becomes alive (reproduction).

    Cells outside [0, height) × [0, width) are treated as permanently dead
    (fixed boundary). They are never added to the returned board.
    """
    # Ignore any input cells outside the fixed board boundary.
    bounded_board = frozenset(
        (row, col)
        for row, col in board
        if 0 <= row < height and 0 <= col < width
    )

    # Collect all candidate cells: every live cell and all their neighbours.
    # Only candidates within bounds need to be evaluated.
    candidates: Set[Tuple[int, int]] = set()
    for row, col in bounded_board:
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                nr, nc = row + dr, col + dc
                if 0 <= nr < height and 0 <= nc < width:
                    candidates.add((nr, nc))

    next_board: Set[Tuple[int, int]] = set()
    for row, col in candidates:
        n = count_neighbours(bounded_board, row, col)
        if (row, col) in bounded_board:
            # Live cell: survives with 2 or 3 neighbours
            if n == 2 or n == 3:
                next_board.add((row, col))
        else:
            # Dead cell: becomes alive with exactly 3 neighbours
            if n == 3:
                next_board.add((row, col))

    return frozenset(next_board)


def random_board(width: int, height: int, density: float = 0.3) -> Board:
    """Return a board with each cell alive with probability `density`."""
    import random

    return frozenset(
        (row, col)
        for row in range(height)
        for col in range(width)
        if random.random() < density
    )
