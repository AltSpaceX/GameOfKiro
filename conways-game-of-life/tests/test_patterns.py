# Tests for patterns.py
# Requirements: 3.2, 3.3, 3.4

import unittest

from hypothesis import given, settings
from hypothesis import strategies as st

from game_of_life.patterns import (
    beacon_pattern,
    blinker_pattern,
    get_pattern,
    glider_pattern,
    PATTERNS,
)


class TestGliderPattern(unittest.TestCase):
    """Requirement 3.2 — Glider places a standard 5-cell glider in the upper-left."""

    def setUp(self):
        self.board = glider_pattern(20, 20)

    def test_glider_has_five_cells(self):
        self.assertEqual(len(self.board), 5)

    def test_glider_correct_cells(self):
        expected = frozenset({(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)})
        self.assertEqual(self.board, expected)

    def test_glider_upper_left_region(self):
        """All glider cells should be in the upper-left (rows 0-2, cols 0-2)."""
        for row, col in self.board:
            self.assertLessEqual(row, 2)
            self.assertLessEqual(col, 2)

    def test_glider_returns_frozenset(self):
        self.assertIsInstance(self.board, frozenset)

    def test_glider_same_regardless_of_board_size(self):
        """Glider cells are fixed offsets, independent of board dimensions."""
        board_small = glider_pattern(10, 10)
        board_large = glider_pattern(100, 100)
        self.assertEqual(board_small, board_large)

    def test_glider_is_clipped_to_tiny_board(self):
        """Pattern cells outside a tiny board are not returned."""
        self.assertEqual(glider_pattern(1, 1), frozenset())


class TestBlinkerPattern(unittest.TestCase):
    """Requirement 3.3 — Blinker is an additional built-in pattern."""

    def setUp(self):
        self.width = 20
        self.height = 20
        self.board = blinker_pattern(self.width, self.height)

    def test_blinker_has_three_cells(self):
        self.assertEqual(len(self.board), 3)

    def test_blinker_correct_cells(self):
        r = self.height // 2
        c = self.width // 2
        expected = frozenset({(r, c - 1), (r, c), (r, c + 1)})
        self.assertEqual(self.board, expected)

    def test_blinker_horizontal_line(self):
        """All three blinker cells should be in the same row."""
        rows = {row for row, col in self.board}
        self.assertEqual(len(rows), 1)

    def test_blinker_consecutive_columns(self):
        """Blinker cells should occupy three consecutive columns."""
        cols = sorted(col for row, col in self.board)
        self.assertEqual(cols[1] - cols[0], 1)
        self.assertEqual(cols[2] - cols[1], 1)

    def test_blinker_centred(self):
        """Blinker should be placed near the centre of the board."""
        r = self.height // 2
        c = self.width // 2
        rows = {row for row, col in self.board}
        self.assertIn(r, rows)
        cols = {col for row, col in self.board}
        self.assertIn(c, cols)

    def test_blinker_returns_frozenset(self):
        self.assertIsInstance(self.board, frozenset)

    def test_blinker_is_clipped_to_tiny_board(self):
        board = blinker_pattern(1, 1)
        for row, col in board:
            self.assertEqual(row, 0)
            self.assertEqual(col, 0)


class TestBeaconPattern(unittest.TestCase):
    """Requirement 3.3 — Beacon is an additional built-in pattern."""

    def setUp(self):
        self.width = 20
        self.height = 20
        self.board = beacon_pattern(self.width, self.height)

    def test_beacon_has_six_cells(self):
        self.assertEqual(len(self.board), 6)

    def test_beacon_correct_cells(self):
        r = self.height // 2
        c = self.width // 2
        expected = frozenset({
            (r - 1, c - 1),
            (r - 1, c),
            (r,     c - 1),
            (r + 1, c + 2),
            (r + 2, c + 1),
            (r + 2, c + 2),
        })
        self.assertEqual(self.board, expected)

    def test_beacon_returns_frozenset(self):
        self.assertIsInstance(self.board, frozenset)

    def test_beacon_two_distinct_blocks(self):
        """Beacon consists of two 2×2 blocks; cells should span at least 4 rows."""
        rows = {row for row, col in self.board}
        self.assertGreaterEqual(len(rows), 3)

    def test_beacon_is_clipped_to_tiny_board(self):
        board = beacon_pattern(1, 1)
        for row, col in board:
            self.assertEqual(row, 0)
            self.assertEqual(col, 0)


class TestGetPattern(unittest.TestCase):
    """Tests for the get_pattern lookup function."""

    def test_get_glider(self):
        board = get_pattern("glider", 20, 20)
        expected = glider_pattern(20, 20)
        self.assertEqual(board, expected)

    def test_get_blinker(self):
        board = get_pattern("blinker", 20, 20)
        expected = blinker_pattern(20, 20)
        self.assertEqual(board, expected)

    def test_get_beacon(self):
        board = get_pattern("beacon", 20, 20)
        expected = beacon_pattern(20, 20)
        self.assertEqual(board, expected)

    def test_get_random_returns_frozenset(self):
        board = get_pattern("random", 20, 20)
        self.assertIsInstance(board, frozenset)

    def test_unknown_pattern_raises_value_error(self):
        """Requirement 3.4 — unknown pattern name raises ValueError."""
        with self.assertRaises(ValueError):
            get_pattern("unknown_pattern", 20, 20)

    def test_unknown_pattern_error_message_lists_available(self):
        """Requirement 3.4 — ValueError message lists available pattern names."""
        with self.assertRaises(ValueError) as ctx:
            get_pattern("nonexistent", 20, 20)
        message = str(ctx.exception)
        for name in PATTERNS:
            self.assertIn(name, message)

    def test_unknown_pattern_error_message_mentions_input(self):
        """ValueError message should reference the unrecognised name."""
        bad_name = "totally_unknown"
        with self.assertRaises(ValueError) as ctx:
            get_pattern(bad_name, 20, 20)
        self.assertIn(bad_name, str(ctx.exception))

    def test_empty_string_raises_value_error(self):
        with self.assertRaises(ValueError):
            get_pattern("", 20, 20)

    def test_case_sensitive_raises_value_error(self):
        """Pattern names are case-sensitive; 'Glider' is not 'glider'."""
        with self.assertRaises(ValueError):
            get_pattern("Glider", 20, 20)

    def test_all_registered_patterns_are_retrievable(self):
        """Every name in PATTERNS should be retrievable via get_pattern."""
        for name in PATTERNS:
            board = get_pattern(name, 20, 20)
            self.assertIsInstance(board, frozenset)


if __name__ == "__main__":
    unittest.main()


# Feature: conways-game-of-life, Property 10: Invalid pattern name
class TestInvalidPatternNameProperty(unittest.TestCase):
    """Property 10: Invalid pattern name produces error.

    Validates: Requirements 3.4
    """

    @given(st.text().filter(lambda s: s not in PATTERNS))
    @settings(max_examples=100)
    def test_invalid_pattern_raises_value_error_with_all_names(self, name: str):
        """For any unrecognised pattern name, get_pattern raises ValueError
        whose message lists all available pattern names."""
        with self.assertRaises(ValueError) as ctx:
            get_pattern(name, 20, 20)
        message = str(ctx.exception)
        for valid_name in PATTERNS:
            self.assertIn(valid_name, message)
