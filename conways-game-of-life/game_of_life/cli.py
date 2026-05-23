"""Command-line entry point for Conway's Game of Life."""

from __future__ import annotations

import argparse
import os
import platform
import sys
import time
from dataclasses import dataclass
from typing import Optional

from game_of_life.board import next_generation
from game_of_life.patterns import PATTERNS, get_pattern
from game_of_life.renderer import render, restore_terminal, setup_terminal


@dataclass(frozen=True)
class Config:
    width: int
    height: int
    delay: float
    pattern: str
    color: bool
    generations: Optional[int] = None


def build_parser() -> argparse.ArgumentParser:
    """Construct and return the argument parser."""
    parser = argparse.ArgumentParser(
        prog="game-of-life",
        description="Run Conway's Game of Life in your terminal.",
    )
    parser.add_argument("--width", type=int, default=40, help="board width (default: 40)")
    parser.add_argument("--height", type=int, default=20, help="board height (default: 20)")
    parser.add_argument(
        "--delay",
        type=float,
        default=0.1,
        help="seconds between generations (default: 0.1)",
    )
    parser.add_argument(
        "--pattern",
        default="random",
        help="starting pattern: random, glider, blinker, or beacon (default: random)",
    )
    color_group = parser.add_mutually_exclusive_group()
    color_group.add_argument(
        "--color",
        dest="color",
        action="store_true",
        default=None,
        help="force ANSI color output",
    )
    color_group.add_argument(
        "--no-color",
        dest="color",
        action="store_false",
        help="disable ANSI color output",
    )
    parser.add_argument(
        "--generations",
        type=int,
        default=None,
        help="stop after this many generations (default: run until Ctrl+C)",
    )
    return parser


def validate_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    """Exit with a descriptive parser error if arguments are invalid."""
    if args.width < 1:
        parser.error("--width must be at least 1")
    if args.height < 1:
        parser.error("--height must be at least 1")
    if args.delay < 0:
        parser.error("--delay must be 0 or greater")
    if args.generations is not None and args.generations < 1:
        parser.error("--generations must be at least 1")


def detect_color(args: argparse.Namespace) -> bool:
    """Resolve the effective color setting from flags and environment."""
    if args.color is not None:
        return args.color
    if os.environ.get("NO_COLOR"):
        return False
    if not sys.stdout.isatty():
        return False
    if platform.system() == "Windows":
        try:
            import colorama
        except ImportError:
            return False
        colorama.just_fix_windows_console()
    return True


def config_from_args(args: argparse.Namespace) -> Config:
    """Build the small immutable runtime config from parsed args."""
    return Config(
        width=args.width,
        height=args.height,
        delay=args.delay,
        pattern=args.pattern,
        color=detect_color(args),
        generations=args.generations,
    )


def run(config: Config) -> None:
    """Run the simulation loop."""
    board = get_pattern(config.pattern, config.width, config.height)
    generation = 0

    setup_terminal()
    try:
        while config.generations is None or generation < config.generations:
            render(board, config.width, config.height, generation, config.color)
            board = next_generation(board, config.width, config.height)
            generation += 1
            if config.generations is None or generation < config.generations:
                time.sleep(config.delay)
    finally:
        restore_terminal()


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    validate_args(parser, args)
    config = config_from_args(args)

    try:
        run(config)
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except ValueError as exc:
        print(exc, file=sys.stderr)
        print(f"Available patterns: {', '.join(sorted(PATTERNS))}", file=sys.stderr)
        raise SystemExit(1) from exc


if __name__ == "__main__":
    main()
