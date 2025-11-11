"""Command line interface for the Typewriter bot."""

from __future__ import annotations

import argparse
import asyncio
import getpass
from typing import Optional

from .config import BotConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Automate AT4 Typewriter lessons")
    parser.add_argument("--base-url", required=True, help="Base URL of the Typewriter instance")
    parser.add_argument("--username", help="Login username or email")
    parser.add_argument("--password", help="Account password")
    parser.add_argument(
        "--show-browser", action="store_true", help="Run with a visible browser window"
    )
    parser.add_argument("--slow-mo", type=int, default=0, help="Delay between actions in ms")
    parser.add_argument(
        "--storage-state",
        help="Optional path to a Playwright storage state JSON file for re-use of sessions",
    )
    parser.add_argument(
        "--download-dir",
        help="Directory where downloaded ZIP lessons should be stored (if supported)",
    )
    parser.add_argument(
        "--max-lessons", type=int, help="Stop after processing this many lessons"
    )
    return parser


def main(argv: Optional[list[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.username:
        args.username = input("Username: ")
    if not args.password:
        args.password = getpass.getpass()

    config = BotConfig.from_args(args)
    from .automation import automate

    asyncio.run(automate(config))


if __name__ == "__main__":
    main()
