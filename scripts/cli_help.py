"""Print the help screen of every command in the installed CLI.

The weekly run of ``.github/workflows/install-test.yml`` runs this twice for
the latest release: in a fresh install, which takes the newest dependencies,
and in the release's locked environment. A difference between the two listings
means a dependency released since then has changed what users see.

Run it with the interpreter of the environment to inspect::

    uv run python scripts/cli_help.py
"""

from __future__ import annotations

import sys
from collections import deque
from collections.abc import Iterator
from typing import Any

import typer
from rich.text import Text
from typer.main import get_command
from typer.testing import CliRunner

from boilerplate.cli import app as boilerplate_app


def command_paths(app: typer.Typer) -> Iterator[tuple[str, ...]]:
    """Yield the path of the app itself, then of every group and command under it.

    Args:
        app: The CLI to walk.

    Yields:
        The words after the program name; empty for the app itself.
    """
    pending: deque[tuple[tuple[str, ...], Any]] = deque([((), get_command(app))])
    while pending:
        path, command = pending.popleft()
        yield path
        children = getattr(command, "commands", {})
        pending.extend(((*path, name), child) for name, child in children.items())


def render_help(app: typer.Typer) -> str:
    """Render every command's help screen as plain text, under its command line.

    Args:
        app: The CLI to render.

    Returns:
        The help screens, in the order ``command_paths`` yields them.

    Raises:
        RuntimeError: If a command's ``--help`` exits with an error.
    """
    runner = CliRunner()
    screens: list[str] = []
    for path in command_paths(app):
        title = " ".join(["boilerplate", *path, "--help"])
        result = runner.invoke(app, [*path, "--help"])
        if result.exit_code != 0:
            raise RuntimeError(f"`{title}` exited {result.exit_code}: {result.output}")
        # Typer styles its output on GitHub Actions even when it is captured.
        screens.append(f"$ {title}\n{Text.from_ansi(result.output).plain}")
    return "\n".join(screens)


def main() -> int:
    """Write the listing to standard output as UTF-8.

    Returns:
        Zero; a failing help screen raises instead.
    """
    sys.stdout.buffer.write(render_help(boilerplate_app).encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
