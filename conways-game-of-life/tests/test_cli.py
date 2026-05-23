"""Tests for cli.py."""

from __future__ import annotations

import subprocess
import sys
import unittest
from unittest import mock

from hypothesis import given, settings
from hypothesis import strategies as st

from game_of_life import cli
from game_of_life.board import next_generation
from game_of_life.patterns import glider_pattern


class TestBuildParser(unittest.TestCase):
    """Requirement 4 — parser exposes the documented CLI arguments."""

    def test_defaults_are_applied(self):
        parser = cli.build_parser()
        args = parser.parse_args([])

        self.assertEqual(args.width, 40)
        self.assertEqual(args.height, 20)
        self.assertEqual(args.delay, 0.1)
        self.assertEqual(args.pattern, "random")
        self.assertIsNone(args.color)
        self.assertIsNone(args.generations)

    def test_help_exits_zero(self):
        parser = cli.build_parser()
        with self.assertRaises(SystemExit) as ctx:
            parser.parse_args(["--help"])
        self.assertEqual(ctx.exception.code, 0)

    def test_color_flags(self):
        parser = cli.build_parser()
        self.assertTrue(parser.parse_args(["--color"]).color)
        self.assertFalse(parser.parse_args(["--no-color"]).color)


class TestValidation(unittest.TestCase):
    """Requirements 4.7 and 4.8 — invalid numeric values are rejected."""

    def _parse_and_validate(self, args):
        parser = cli.build_parser()
        parsed = parser.parse_args(args)
        cli.validate_args(parser, parsed)

    def test_invalid_width_exits_non_zero(self):
        with self.assertRaises(SystemExit) as ctx:
            self._parse_and_validate(["--width", "0"])
        self.assertNotEqual(ctx.exception.code, 0)

    def test_invalid_height_exits_non_zero(self):
        with self.assertRaises(SystemExit) as ctx:
            self._parse_and_validate(["--height", "0"])
        self.assertNotEqual(ctx.exception.code, 0)

    def test_negative_delay_exits_non_zero(self):
        with self.assertRaises(SystemExit) as ctx:
            self._parse_and_validate(["--delay", "-0.1"])
        self.assertNotEqual(ctx.exception.code, 0)

    def test_invalid_generation_limit_exits_non_zero(self):
        with self.assertRaises(SystemExit) as ctx:
            self._parse_and_validate(["--generations", "0"])
        self.assertNotEqual(ctx.exception.code, 0)


class TestColorDetection(unittest.TestCase):
    """Requirement 4.5 — color can be forced, disabled, or auto-detected."""

    def test_forced_color_true(self):
        args = cli.build_parser().parse_args(["--color"])
        self.assertTrue(cli.detect_color(args))

    def test_forced_color_false(self):
        args = cli.build_parser().parse_args(["--no-color"])
        self.assertFalse(cli.detect_color(args))

    @mock.patch.dict("os.environ", {"NO_COLOR": "1"})
    def test_no_color_environment_disables_auto_color(self):
        args = cli.build_parser().parse_args([])
        self.assertFalse(cli.detect_color(args))


class TestRunAndMain(unittest.TestCase):
    """Requirements 3.4, 4.9, and 5 — executable CLI behavior."""

    def test_run_one_generation_calls_renderer_and_restores_terminal(self):
        config = cli.Config(
            width=5,
            height=5,
            delay=0,
            pattern="glider",
            color=False,
            generations=1,
        )

        with mock.patch("game_of_life.cli.setup_terminal") as setup, \
             mock.patch("game_of_life.cli.restore_terminal") as restore, \
             mock.patch("game_of_life.cli.render") as render, \
             mock.patch("game_of_life.cli.time.sleep") as sleep:
            cli.run(config)

        setup.assert_called_once()
        restore.assert_called_once()
        render.assert_called_once()
        sleep.assert_not_called()

    def test_package_help_smoke_test(self):
        result = subprocess.run(
            [sys.executable, "-m", "game_of_life", "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("--width", result.stdout)
        self.assertIn("--pattern", result.stdout)

    def test_invalid_pattern_exits_non_zero(self):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "game_of_life",
                "--pattern",
                "not-a-pattern",
                "--generations",
                "1",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Available patterns", result.stderr)

    def test_glider_one_generation_matches_known_state(self):
        board = glider_pattern(10, 10)
        result = next_generation(board, width=10, height=10)
        expected = frozenset({(1, 0), (1, 2), (2, 1), (2, 2), (3, 1)})
        self.assertEqual(result, expected)


class TestCliValidationProperties(unittest.TestCase):
    # Feature: conways-game-of-life, Property 11: CLI rejects non-positive dimensions

    @given(value=st.integers(max_value=0))
    @settings(max_examples=50)
    def test_non_positive_width_is_rejected(self, value):
        parser = cli.build_parser()
        args = parser.parse_args(["--width", str(value)])
        with self.assertRaises(SystemExit):
            cli.validate_args(parser, args)

    @given(value=st.integers(max_value=0))
    @settings(max_examples=50)
    def test_non_positive_height_is_rejected(self, value):
        parser = cli.build_parser()
        args = parser.parse_args(["--height", str(value)])
        with self.assertRaises(SystemExit):
            cli.validate_args(parser, args)

    # Feature: conways-game-of-life, Property 12: CLI rejects negative delay

    @given(
        value=st.floats(
            min_value=-1000,
            max_value=-0.001,
            allow_nan=False,
            allow_infinity=False,
        )
    )
    @settings(max_examples=50)
    def test_negative_delay_is_rejected(self, value):
        parser = cli.build_parser()
        args = parser.parse_args(["--delay", f"{value:.6f}"])
        with self.assertRaises(SystemExit):
            cli.validate_args(parser, args)


if __name__ == "__main__":
    unittest.main()
