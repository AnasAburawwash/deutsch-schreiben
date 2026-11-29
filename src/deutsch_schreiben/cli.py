"""Command-line entry point ``ds``.

DVC stages call subcommands of ``ds`` (ADR 0006). Subcommands are added together
with the stages that use them.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from deutsch_schreiben import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ds",
        description="Pipeline commands for deutsch-schreiben.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
