"""The help each command prints shows no type beside on/off options."""

import re
from typing import Any, cast

import pytest
from typer.main import get_command
from typer.testing import CliRunner

from boilerplate.cli import cli

_ANSI = re.compile(r"\x1b\[[0-9;]*m")
# Read from the app, so a command registered without the shared class fails here.
_COMMANDS = ("", *cast(Any, get_command(cli.app)).commands)


def _help(runner: CliRunner, command: str) -> str:
    """Return ``command``'s help as plain text, wide enough not to wrap."""
    args = [command, "--help"] if command else ["--help"]
    result = runner.invoke(cli.app, args, env={"COLUMNS": "200"})
    assert result.exit_code == 0, result.output
    return _ANSI.sub("", result.output)


class TestOptionTypes:
    @pytest.mark.parametrize("command", _COMMANDS)
    def test_an_on_off_option_shows_no_type(
        self, typer_cli_runner: CliRunner, command: str
    ) -> None:
        text = _help(typer_cli_runner, command)

        assert "--help" in text
        assert "<bool>" not in text

    def test_an_option_that_takes_a_value_shows_its_type(
        self, typer_cli_runner: CliRunner
    ) -> None:
        text = _help(typer_cli_runner, "new")

        assert re.search(r"--data-file +<path>", text)
        assert re.search(r"--format +<text\|json>", text)

    def test_a_repeatable_option_shows_the_type_of_one_value(
        self, typer_cli_runner: CliRunner
    ) -> None:
        text = _help(typer_cli_runner, "new")

        assert re.search(r"--data +<str>", text)
