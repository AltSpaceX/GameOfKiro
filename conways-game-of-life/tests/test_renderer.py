# Tests for renderer.py
# Covers: render function output
# Requirements: 2.1, 2.2, 2.3, 2.5, 2.6, 2.7

import io
import sys
import unittest

from hypothesis import given, settings
from hypothesis import strategies as st

from game_of_life.renderer import DEAD_CHAR, LIVE_CHAR, render

# ANSI codes used by the renderer
_GREEN = "\033[32m"
_DIM = "\033[2m"
_RESET = "\033[0m"
_HOME = "\033[H"


def _capture_render(board, width, height, generation, color):
    """Helper: call render() and return the captured stdout string."""
    buf = io.StringIO()
    original = sys.stdout
    sys.stdout = buf
    try:
        render(board, width, height, generation, color)
    finally:
        sys.stdout = original
    return buf.getvalue()


def _cell_rows(output, height):
    """Return only the rendered board rows, without cursor movement codes."""
    return output.replace(_HOME, "").splitlines()[:height]


class TestRenderGenerationNumber(unittest.TestCase):
    """Requirement 2.5 — rendered output contains the generation number."""

    def test_generation_number_present_in_output(self):
        """render() includes the current generation number in its output."""
        board = frozenset()
        output = _capture_render(board, width=5, height=3, generation=42, color=False)
        self.assertIn("42", output)

    def test_generation_zero_present(self):
        """Generation 0 is included in the output."""
        board = frozenset()
        output = _capture_render(board, width=5, height=3, generation=0, color=False)
        self.assertIn("0", output)

    def test_large_generation_number_present(self):
        """Large generation numbers are included in the output."""
        board = frozenset()
        output = _capture_render(board, width=5, height=3, generation=99999, color=False)
        self.assertIn("99999", output)

    def test_generation_label_present(self):
        """Output contains the 'Generation:' label alongside the number."""
        board = frozenset()
        output = _capture_render(board, width=5, height=3, generation=7, color=False)
        self.assertIn("Generation:", output)
        self.assertIn("7", output)


class TestRenderCellCharacters(unittest.TestCase):
    """Requirements 2.1, 2.2, 2.3 — live and dead cell characters appear in output."""

    def test_live_char_present_for_live_cell(self):
        """LIVE_CHAR (█) appears in output when there is at least one live cell."""
        # Single live cell at (0, 0) on a 3×3 board
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=False)
        self.assertIn(LIVE_CHAR, output)

    def test_dead_char_present_for_dead_cell(self):
        """DEAD_CHAR (space) appears in output when there is at least one dead cell."""
        # Single live cell on a 3×3 board — remaining 8 cells are dead
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=False)
        self.assertIn(DEAD_CHAR, output)

    def test_all_dead_board_has_only_dead_chars(self):
        """An empty board produces only DEAD_CHAR cell characters (no LIVE_CHAR)."""
        board = frozenset()
        output = _capture_render(board, width=4, height=2, generation=0, color=False)
        # Strip the generation line and ANSI home sequence to count cell chars
        cell_lines = [
            line for line in output.splitlines()
            if "Generation" not in line and line != _HOME.strip()
        ]
        cell_content = "".join(cell_lines)
        self.assertNotIn(LIVE_CHAR, cell_content)
        self.assertIn(DEAD_CHAR, cell_content)

    def test_all_live_board_has_only_live_chars(self):
        """A fully populated board produces only LIVE_CHAR cell characters."""
        width, height = 3, 2
        board = frozenset((r, c) for r in range(height) for c in range(width))
        output = _capture_render(board, width=width, height=height, generation=1, color=False)
        cell_lines = [
            line for line in output.splitlines()
            if "Generation" not in line and line != _HOME.strip()
        ]
        cell_content = "".join(cell_lines)
        self.assertNotIn(DEAD_CHAR, cell_content)
        self.assertIn(LIVE_CHAR, cell_content)

    def test_correct_number_of_cell_characters(self):
        """Output contains exactly width × height cell characters."""
        width, height = 4, 3
        board = frozenset([(0, 0), (1, 2)])
        output = _capture_render(board, width=width, height=height, generation=5, color=False)
        # Count live and dead characters in only the board area.
        cell_content = "".join(_cell_rows(output, height))
        live_count = cell_content.count(LIVE_CHAR)
        dead_count = cell_content.count(DEAD_CHAR)
        self.assertEqual(live_count + dead_count, width * height)

    def test_live_cell_position_correct(self):
        """The live character appears at the correct position in the output."""
        # Place a single live cell at (0, 0) on a 3×1 board
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=1, generation=0, color=False)
        # Find the first row of cell output (skip the _HOME sequence)
        cell_row = _cell_rows(output, height=1)[0]
        self.assertEqual(cell_row[0], LIVE_CHAR)
        self.assertEqual(cell_row[1], DEAD_CHAR)
        self.assertEqual(cell_row[2], DEAD_CHAR)


class TestRenderColorMode(unittest.TestCase):
    """Requirements 2.6, 2.7 — ANSI color codes present/absent based on color flag."""

    def test_ansi_codes_present_when_color_true(self):
        """ANSI escape codes appear in output when color=True."""
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=True)
        # At least one ANSI escape sequence should be present
        self.assertIn("\033[", output)

    def test_green_code_present_for_live_cell_when_color_true(self):
        """Green ANSI code wraps live cells when color=True."""
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=True)
        self.assertIn(_GREEN, output)

    def test_dim_code_present_for_dead_cell_when_color_true(self):
        """Dim ANSI code wraps dead cells when color=True."""
        # Board with at least one dead cell
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=True)
        self.assertIn(_DIM, output)

    def test_reset_code_present_when_color_true(self):
        """Reset ANSI code appears in output when color=True."""
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=True)
        self.assertIn(_RESET, output)

    def test_no_ansi_color_codes_when_color_false(self):
        """No ANSI color codes (green/dim) appear in output when color=False."""
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=False)
        self.assertNotIn(_GREEN, output)
        self.assertNotIn(_DIM, output)

    def test_no_reset_code_when_color_false(self):
        """No ANSI reset code appears in output when color=False."""
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=False)
        self.assertNotIn(_RESET, output)

    def test_plain_chars_still_present_when_color_false(self):
        """Live and dead characters are still present in plain (no-color) output."""
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=False)
        self.assertIn(LIVE_CHAR, output)
        self.assertIn(DEAD_CHAR, output)

    def test_plain_chars_still_present_when_color_true(self):
        """Live and dead characters are still present even when color=True."""
        board = frozenset([(0, 0)])
        output = _capture_render(board, width=3, height=3, generation=1, color=True)
        self.assertIn(LIVE_CHAR, output)
        self.assertIn(DEAD_CHAR, output)

    def test_color_false_output_has_no_escape_sequences(self):
        """Output with color=False contains no ANSI escape sequences at all."""
        board = frozenset([(0, 0), (1, 1)])
        output = _capture_render(board, width=4, height=4, generation=3, color=False)
        # The only escape sequence allowed is the HOME cursor move (\033[H)
        # Strip that and verify no other escape sequences remain
        output_without_home = output.replace(_HOME, "")
        self.assertNotIn("\033[", output_without_home)


# Feature: conways-game-of-life, Property 8: Renderer includes generation number
class TestRenderGenerationProperty(unittest.TestCase):
    """Property 8: render output contains the generation number."""

    @given(generation=st.integers(min_value=0, max_value=1_000_000))
    @settings(max_examples=50)
    def test_generation_number_is_rendered(self, generation):
        output = _capture_render(
            frozenset(),
            width=3,
            height=2,
            generation=generation,
            color=False,
        )
        self.assertIn(str(generation), output)


# Feature: conways-game-of-life, Property 9: Renderer represents every cell
class TestRenderCellCountProperty(unittest.TestCase):
    """Property 9: render output contains one cell character per grid position."""

    @given(
        width=st.integers(min_value=1, max_value=20),
        height=st.integers(min_value=1, max_value=20),
        cells=st.frozensets(
            st.tuples(
                st.integers(min_value=0, max_value=19),
                st.integers(min_value=0, max_value=19),
            )
        ),
    )
    @settings(max_examples=50)
    def test_rendered_cell_count_matches_board_size(self, width, height, cells):
        board = frozenset(
            (row, col)
            for row, col in cells
            if row < height and col < width
        )
        output = _capture_render(
            board,
            width=width,
            height=height,
            generation=0,
            color=False,
        )
        cell_content = "".join(_cell_rows(output, height))
        self.assertEqual(
            cell_content.count(LIVE_CHAR) + cell_content.count(DEAD_CHAR),
            width * height,
        )


if __name__ == "__main__":
    unittest.main()
