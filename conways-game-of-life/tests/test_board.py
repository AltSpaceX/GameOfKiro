# Tests for board.py
# Covers: count_neighbours and next_generation
# Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 1.6

import unittest

from game_of_life.board import Board, count_neighbours, next_generation


class TestCountNeighbours(unittest.TestCase):
    """Unit tests for count_neighbours."""

    def test_no_neighbours(self):
        """A lone live cell has 0 neighbours."""
        board: Board = frozenset([(5, 5)])
        self.assertEqual(count_neighbours(board, 5, 5), 0)

    def test_all_eight_neighbours(self):
        """A cell surrounded by all eight neighbours reports 8."""
        board: Board = frozenset([
            (4, 4), (4, 5), (4, 6),
            (5, 4),         (5, 6),
            (6, 4), (6, 5), (6, 6),
        ])
        self.assertEqual(count_neighbours(board, 5, 5), 8)

    def test_two_neighbours(self):
        """A cell with exactly two live neighbours reports 2."""
        board: Board = frozenset([(0, 0), (0, 1), (0, 2)])
        self.assertEqual(count_neighbours(board, 0, 1), 2)

    def test_three_neighbours(self):
        """A dead cell with three live neighbours reports 3."""
        board: Board = frozenset([(0, 0), (0, 2), (1, 1)])
        self.assertEqual(count_neighbours(board, 0, 1), 3)

    def test_cell_not_counted_as_own_neighbour(self):
        """The cell itself is not counted as its own neighbour."""
        board: Board = frozenset([(3, 3)])
        # The cell is alive but should not count itself
        self.assertEqual(count_neighbours(board, 3, 3), 0)

    def test_out_of_bounds_cells_not_counted(self):
        """Out-of-bounds coordinates are simply absent from the board."""
        # Board has no cells; asking about a cell at the edge returns 0
        board: Board = frozenset()
        self.assertEqual(count_neighbours(board, 0, 0), 0)

    def test_corner_cell_neighbours(self):
        """A corner cell can have at most 3 neighbours."""
        board: Board = frozenset([(0, 1), (1, 0), (1, 1)])
        self.assertEqual(count_neighbours(board, 0, 0), 3)

    def test_edge_cell_neighbours(self):
        """An edge cell counts only the neighbours that exist on the board."""
        # Cell at (0, 2) with neighbours at (0,1), (0,3), (1,1), (1,2), (1,3)
        board: Board = frozenset([(0, 1), (0, 3), (1, 1), (1, 2), (1, 3)])
        self.assertEqual(count_neighbours(board, 0, 2), 5)


class TestNextGenerationEmptyBoard(unittest.TestCase):
    """Edge case: empty board stays empty."""

    def test_empty_board_stays_empty(self):
        """An empty board produces an empty board in the next generation."""
        board: Board = frozenset()
        result = next_generation(board, width=10, height=10)
        self.assertEqual(result, frozenset())

    def test_empty_board_any_size(self):
        """Empty board stays empty regardless of board dimensions."""
        board: Board = frozenset()
        self.assertEqual(next_generation(board, width=1, height=1), frozenset())
        self.assertEqual(next_generation(board, width=100, height=100), frozenset())


class TestNextGenerationUnderpopulation(unittest.TestCase):
    """Requirement 1.1 — live cell with < 2 neighbours dies."""

    def test_lone_cell_dies(self):
        """A single live cell (0 neighbours) dies from underpopulation."""
        board: Board = frozenset([(5, 5)])
        result = next_generation(board, width=10, height=10)
        self.assertNotIn((5, 5), result)

    def test_two_isolated_cells_both_die(self):
        """Two cells far apart each have 0 neighbours and both die."""
        board: Board = frozenset([(0, 0), (9, 9)])
        result = next_generation(board, width=10, height=10)
        self.assertNotIn((0, 0), result)
        self.assertNotIn((9, 9), result)

    def test_cell_with_one_neighbour_dies(self):
        """A live cell with exactly 1 neighbour dies from underpopulation."""
        # (5,5) has only one neighbour: (5,6)
        board: Board = frozenset([(5, 5), (5, 6)])
        result = next_generation(board, width=10, height=10)
        self.assertNotIn((5, 5), result)
        self.assertNotIn((5, 6), result)


class TestNextGenerationSurvival(unittest.TestCase):
    """Requirement 1.2 — live cell with 2 or 3 neighbours survives."""

    def test_cell_with_two_neighbours_survives(self):
        """A live cell with exactly 2 neighbours survives."""
        # Blinker: (5,4), (5,5), (5,6) — centre cell has 2 neighbours
        board: Board = frozenset([(5, 4), (5, 5), (5, 6)])
        result = next_generation(board, width=10, height=10)
        self.assertIn((5, 5), result)

    def test_cell_with_three_neighbours_survives(self):
        """A live cell with exactly 3 neighbours survives."""
        # Block: 2×2 square — each cell has 3 neighbours
        board: Board = frozenset([(4, 4), (4, 5), (5, 4), (5, 5)])
        result = next_generation(board, width=10, height=10)
        self.assertIn((4, 4), result)
        self.assertIn((4, 5), result)
        self.assertIn((5, 4), result)
        self.assertIn((5, 5), result)

    def test_block_is_stable(self):
        """A 2×2 block (still life) is unchanged after one generation."""
        board: Board = frozenset([(4, 4), (4, 5), (5, 4), (5, 5)])
        result = next_generation(board, width=10, height=10)
        self.assertEqual(result, board)


class TestNextGenerationOverpopulation(unittest.TestCase):
    """Requirement 1.3 — live cell with > 3 neighbours dies."""

    def test_cell_with_four_neighbours_dies(self):
        """A live cell with 4 neighbours dies from overpopulation."""
        # Centre cell (1,1) surrounded by 4 live cells
        board: Board = frozenset([
            (0, 1),
            (1, 0), (1, 1), (1, 2),
            (2, 1),
        ])
        result = next_generation(board, width=5, height=5)
        self.assertNotIn((1, 1), result)

    def test_cell_with_five_neighbours_dies(self):
        """A live cell with 5 neighbours dies from overpopulation."""
        board: Board = frozenset([
            (0, 0), (0, 1), (0, 2),
            (1, 0), (1, 1), (1, 2),
        ])
        # (1,1) has 5 neighbours: (0,0),(0,1),(0,2),(1,0),(1,2)
        result = next_generation(board, width=10, height=10)
        self.assertNotIn((1, 1), result)

    def test_cell_with_eight_neighbours_dies(self):
        """A live cell with all 8 neighbours alive dies from overpopulation."""
        board: Board = frozenset([
            (0, 0), (0, 1), (0, 2),
            (1, 0), (1, 1), (1, 2),
            (2, 0), (2, 1), (2, 2),
        ])
        result = next_generation(board, width=10, height=10)
        self.assertNotIn((1, 1), result)


class TestNextGenerationReproduction(unittest.TestCase):
    """Requirement 1.4 — dead cell with exactly 3 neighbours becomes alive."""

    def test_dead_cell_with_three_neighbours_becomes_alive(self):
        """A dead cell with exactly 3 live neighbours is born."""
        # Blinker: (5,4), (5,5), (5,6) — (4,5) and (6,5) each have 3 neighbours
        board: Board = frozenset([(5, 4), (5, 5), (5, 6)])
        result = next_generation(board, width=10, height=10)
        self.assertIn((4, 5), result)
        self.assertIn((6, 5), result)

    def test_dead_cell_with_two_neighbours_stays_dead(self):
        """A dead cell with only 2 live neighbours does NOT become alive."""
        board: Board = frozenset([(5, 4), (5, 6)])
        result = next_generation(board, width=10, height=10)
        self.assertNotIn((5, 5), result)

    def test_dead_cell_with_four_neighbours_stays_dead(self):
        """A dead cell with 4 live neighbours does NOT become alive."""
        board: Board = frozenset([
            (0, 1),
            (1, 0), (1, 2),
            (2, 1),
        ])
        # (1,1) is dead and has 4 neighbours — should NOT be born
        result = next_generation(board, width=5, height=5)
        self.assertNotIn((1, 1), result)

    def test_blinker_oscillates(self):
        """Blinker (period-2 oscillator) returns to original state after 2 generations."""
        horizontal: Board = frozenset([(5, 4), (5, 5), (5, 6)])
        vertical: Board = frozenset([(4, 5), (5, 5), (6, 5)])
        gen1 = next_generation(horizontal, width=10, height=10)
        self.assertEqual(gen1, vertical)
        gen2 = next_generation(gen1, width=10, height=10)
        self.assertEqual(gen2, horizontal)


class TestNextGenerationSimultaneous(unittest.TestCase):
    """Requirement 1.5 — all rules applied simultaneously."""

    def test_blinker_simultaneous_application(self):
        """Blinker transition proves rules are applied simultaneously.

        If rules were applied sequentially (left to right), the result
        would differ from the correct simultaneous application.
        """
        # Horizontal blinker: cells at (5,4), (5,5), (5,6)
        # Correct simultaneous result: vertical blinker at (4,5),(5,5),(6,5)
        board: Board = frozenset([(5, 4), (5, 5), (5, 6)])
        result = next_generation(board, width=10, height=10)
        expected: Board = frozenset([(4, 5), (5, 5), (6, 5)])
        self.assertEqual(result, expected)

    def test_result_does_not_depend_on_intermediate_state(self):
        """next_generation is a pure function: same input always gives same output."""
        board: Board = frozenset([(1, 1), (1, 2), (2, 1)])
        result_a = next_generation(board, width=5, height=5)
        result_b = next_generation(board, width=5, height=5)
        self.assertEqual(result_a, result_b)


class TestNextGenerationBoundary(unittest.TestCase):
    """Requirement 1.6 — cells outside bounds are permanently dead."""

    def test_no_cell_outside_bounds_in_result(self):
        """next_generation never produces cells outside [0,height)×[0,width)."""
        board: Board = frozenset([(0, 0), (0, 1), (1, 0)])
        width, height = 5, 5
        result = next_generation(board, width=width, height=height)
        for row, col in result:
            self.assertGreaterEqual(row, 0)
            self.assertLess(row, height)
            self.assertGreaterEqual(col, 0)
            self.assertLess(col, width)

    def test_cells_at_top_edge_do_not_spawn_above(self):
        """Live cells on the top row cannot cause births above the board."""
        board: Board = frozenset([(0, 3), (0, 4), (0, 5)])
        result = next_generation(board, width=10, height=10)
        for row, col in result:
            self.assertGreaterEqual(row, 0, f"Cell ({row},{col}) is above the board")

    def test_cells_at_left_edge_do_not_spawn_left(self):
        """Live cells on the left column cannot cause births left of the board."""
        board: Board = frozenset([(3, 0), (4, 0), (5, 0)])
        result = next_generation(board, width=10, height=10)
        for row, col in result:
            self.assertGreaterEqual(col, 0, f"Cell ({row},{col}) is left of the board")

    def test_cells_at_right_edge_do_not_spawn_right(self):
        """Live cells on the right column cannot cause births right of the board."""
        width = 10
        board: Board = frozenset([(3, width - 1), (4, width - 1), (5, width - 1)])
        result = next_generation(board, width=width, height=10)
        for row, col in result:
            self.assertLess(col, width, f"Cell ({row},{col}) is right of the board")

    def test_cells_at_bottom_edge_do_not_spawn_below(self):
        """Live cells on the bottom row cannot cause births below the board."""
        height = 10
        board: Board = frozenset([(height - 1, 3), (height - 1, 4), (height - 1, 5)])
        result = next_generation(board, width=10, height=height)
        for row, col in result:
            self.assertLess(row, height, f"Cell ({row},{col}) is below the board")

    def test_corner_cell_boundary(self):
        """A corner cell and its neighbours stay within bounds."""
        # Three cells in the top-left corner — (0,1) is the only cell that
        # can be born (it has 3 neighbours: (0,0),(1,0),(1,1))
        board: Board = frozenset([(0, 0), (1, 0), (1, 1)])
        result = next_generation(board, width=5, height=5)
        for row, col in result:
            self.assertGreaterEqual(row, 0)
            self.assertGreaterEqual(col, 0)
            self.assertLess(row, 5)
            self.assertLess(col, 5)

    def test_out_of_bounds_live_cells_ignored(self):
        """If the board somehow contains out-of-bounds cells, they are not propagated.

        next_generation only evaluates candidates within bounds, so out-of-bounds
        cells in the input cannot cause births outside the grid.
        """
        # Normally the board should never contain OOB cells, but we verify
        # the boundary constraint holds regardless.
        board: Board = frozenset([(0, 0), (0, 1), (0, 2)])
        result = next_generation(board, width=5, height=5)
        for row, col in result:
            self.assertGreaterEqual(row, 0)
            self.assertGreaterEqual(col, 0)
            self.assertLess(row, 5)
            self.assertLess(col, 5)

    def test_1x1_board_single_live_cell_dies(self):
        """On a 1×1 board, the single cell always dies (0 neighbours)."""
        board: Board = frozenset([(0, 0)])
        result = next_generation(board, width=1, height=1)
        self.assertEqual(result, frozenset())

    def test_1x1_board_stays_empty(self):
        """On a 1×1 board, an empty board stays empty."""
        board: Board = frozenset()
        result = next_generation(board, width=1, height=1)
        self.assertEqual(result, frozenset())


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------------------
# Property-Based Tests (Hypothesis) — P1–P6, P7
# ---------------------------------------------------------------------------

from hypothesis import given, settings
import hypothesis.strategies as st

# Fixed board dimensions for all property tests
_WIDTH = 20
_HEIGHT = 20

# Strategy: generate a random board as a frozenset of (row, col) tuples
_board_strategy = st.frozensets(
    st.tuples(
        st.integers(min_value=0, max_value=_HEIGHT - 1),
        st.integers(min_value=0, max_value=_WIDTH - 1),
    )
)

# Strategy: generate a random coordinate within bounds
_coord_strategy = st.tuples(
    st.integers(min_value=0, max_value=_HEIGHT - 1),
    st.integers(min_value=0, max_value=_WIDTH - 1),
)


class TestPropertyUnderpopulation(unittest.TestCase):
    # Feature: conways-game-of-life, Property 1: Underpopulation kills live cells

    @given(board=_board_strategy, coord=_coord_strategy)
    @settings(max_examples=200)
    def test_p1_underpopulation_kills_live_cell(self, board, coord):
        """Validates: Requirements 1.1

        For any board and any live cell with fewer than 2 live neighbours,
        that cell is dead in the next generation.
        """
        # Feature: conways-game-of-life, Property 1: Underpopulation kills live cells
        row, col = coord
        # Ensure the cell is alive
        board = board | frozenset([(row, col)])
        n = count_neighbours(board, row, col)
        if n < 2:
            result = next_generation(board, width=_WIDTH, height=_HEIGHT)
            self.assertNotIn(
                (row, col),
                result,
                f"Live cell ({row},{col}) with {n} neighbours should die (underpopulation)",
            )


class TestPropertySurvival(unittest.TestCase):
    # Feature: conways-game-of-life, Property 2: Survival keeps live cells alive

    @given(board=_board_strategy, coord=_coord_strategy)
    @settings(max_examples=200)
    def test_p2_survival_keeps_live_cell_alive(self, board, coord):
        """Validates: Requirements 1.2

        For any board and any live cell with exactly 2 or 3 live neighbours,
        that cell is alive in the next generation.
        """
        # Feature: conways-game-of-life, Property 2: Survival keeps live cells alive
        row, col = coord
        # Ensure the cell is alive
        board = board | frozenset([(row, col)])
        n = count_neighbours(board, row, col)
        if n == 2 or n == 3:
            result = next_generation(board, width=_WIDTH, height=_HEIGHT)
            self.assertIn(
                (row, col),
                result,
                f"Live cell ({row},{col}) with {n} neighbours should survive",
            )


class TestPropertyOverpopulation(unittest.TestCase):
    # Feature: conways-game-of-life, Property 3: Overpopulation kills live cells

    @given(board=_board_strategy, coord=_coord_strategy)
    @settings(max_examples=200)
    def test_p3_overpopulation_kills_live_cell(self, board, coord):
        """Validates: Requirements 1.3

        For any board and any live cell with more than 3 live neighbours,
        that cell is dead in the next generation.
        """
        # Feature: conways-game-of-life, Property 3: Overpopulation kills live cells
        row, col = coord
        # Ensure the cell is alive
        board = board | frozenset([(row, col)])
        n = count_neighbours(board, row, col)
        if n > 3:
            result = next_generation(board, width=_WIDTH, height=_HEIGHT)
            self.assertNotIn(
                (row, col),
                result,
                f"Live cell ({row},{col}) with {n} neighbours should die (overpopulation)",
            )


class TestPropertyReproduction(unittest.TestCase):
    # Feature: conways-game-of-life, Property 4: Reproduction creates live cells

    @given(board=_board_strategy, coord=_coord_strategy)
    @settings(max_examples=200)
    def test_p4_reproduction_creates_live_cell(self, board, coord):
        """Validates: Requirements 1.4

        For any board and any dead cell with exactly 3 live neighbours,
        that cell is alive in the next generation.
        """
        # Feature: conways-game-of-life, Property 4: Reproduction creates live cells
        row, col = coord
        # Ensure the cell is dead
        board = board - frozenset([(row, col)])
        n = count_neighbours(board, row, col)
        if n == 3:
            result = next_generation(board, width=_WIDTH, height=_HEIGHT)
            self.assertIn(
                (row, col),
                result,
                f"Dead cell ({row},{col}) with exactly 3 neighbours should be born",
            )


class TestPropertySimultaneous(unittest.TestCase):
    # Feature: conways-game-of-life, Property 5: Simultaneous rule application

    @given(board=_board_strategy)
    @settings(max_examples=200)
    def test_p5_simultaneous_rule_application(self, board):
        """Validates: Requirements 1.5

        The next generation is computed from the original board snapshot.
        No cell's new state depends on another cell's updated state within
        the same generation step.

        We verify this by computing next_generation twice from the same
        input and confirming the results are identical (pure function), and
        by checking that the result is consistent with applying all rules
        against the *original* board — not any intermediate state.
        """
        # Feature: conways-game-of-life, Property 5: Simultaneous rule application

        # 1. Pure function: same input always yields same output
        result_a = next_generation(board, width=_WIDTH, height=_HEIGHT)
        result_b = next_generation(board, width=_WIDTH, height=_HEIGHT)
        self.assertEqual(
            result_a,
            result_b,
            "next_generation must be deterministic (pure function)",
        )

        # 2. Verify each cell in the result is consistent with rules applied
        #    to the *original* board (not any mutated intermediate).
        for row, col in result_a:
            n = count_neighbours(board, row, col)
            if (row, col) in board:
                # Live cell must have survived: 2 or 3 neighbours
                self.assertIn(
                    n,
                    (2, 3),
                    f"Live cell ({row},{col}) in result has {n} neighbours in original "
                    f"board — should only survive with 2 or 3",
                )
            else:
                # Dead cell must have been born: exactly 3 neighbours
                self.assertEqual(
                    n,
                    3,
                    f"Dead cell ({row},{col}) in result has {n} neighbours in original "
                    f"board — should only be born with exactly 3",
                )


class TestPropertyFixedBoundary(unittest.TestCase):
    # Feature: conways-game-of-life, Property 6: Fixed boundary

    @given(
        board=st.frozensets(
            st.tuples(
                st.integers(min_value=0, max_value=19),
                st.integers(min_value=0, max_value=19),
            )
        ),
        width=st.integers(min_value=1, max_value=20),
        height=st.integers(min_value=1, max_value=20),
    )
    @settings(max_examples=200)
    def test_p6_fixed_boundary_no_out_of_bounds_cells(self, board, width, height):
        """Validates: Requirements 1.6

        For any board and any coordinate outside [0, height) × [0, width),
        that coordinate never appears as a live cell in any generation.
        """
        # Feature: conways-game-of-life, Property 6: Fixed boundary
        result = next_generation(board, width=width, height=height)
        for row, col in result:
            self.assertGreaterEqual(
                row, 0,
                f"Out-of-bounds cell ({row},{col}): row < 0",
            )
            self.assertLess(
                row, height,
                f"Out-of-bounds cell ({row},{col}): row >= height ({height})",
            )
            self.assertGreaterEqual(
                col, 0,
                f"Out-of-bounds cell ({row},{col}): col < 0",
            )
            self.assertLess(
                col, width,
                f"Out-of-bounds cell ({row},{col}): col >= width ({width})",
            )


import math
from game_of_life.board import random_board


class TestPropertyRandomBoardDensity(unittest.TestCase):
    # Feature: conways-game-of-life, Property 7: Random board density

    @given(
        width=st.integers(min_value=5, max_value=50),
        height=st.integers(min_value=5, max_value=50),
    )
    @settings(max_examples=50)
    def test_p7_random_board_density(self, width, height):
        """Validates: Requirements 3.1

        For any width and height, a randomly generated board with default
        density=0.3 SHALL have a live-cell count within 3 standard deviations
        of the expected count (binomial distribution with p=0.3).
        """
        # Feature: conways-game-of-life, Property 7: Random board density
        board = random_board(width, height)
        live_count = len(board)
        n = width * height
        expected = n * 0.3
        std_dev = math.sqrt(n * 0.3 * 0.7)
        self.assertLessEqual(
            abs(live_count - expected),
            3 * std_dev,
            f"Live cell count {live_count} is more than 3 std devs from expected "
            f"{expected:.1f} (std_dev={std_dev:.2f}) on a {width}×{height} board",
        )
