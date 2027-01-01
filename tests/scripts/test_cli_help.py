"""Tests for scripts/cli_help.py.

``tests/`` has no ``__init__.py`` files anywhere (pytest collects it with
``--import-mode=importlib``), so this module mirrors that: no package init is added
here either.
"""

import sys
from pathlib import Path

import pytest
import typer

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from cli_help import command_paths, render_help


@pytest.fixture
def app() -> typer.Typer:
    """Build a CLI with one top-level command and one group holding a command."""
    root = typer.Typer()
    group = typer.Typer()

    @root.command()
    def build() -> None:
        """Build the thing."""

    @group.command()
    def show(verbose: bool = False) -> None:
        """Show the settings."""

    root.add_typer(group, name="config")
    return root


class TestCommandPaths:
    def test_lists_the_app_every_group_and_every_nested_command(
        self, app: typer.Typer
    ) -> None:
        assert sorted(command_paths(app)) == [
            (),
            ("build",),
            ("config",),
            ("config", "show"),
        ]


class TestRenderHelp:
    def test_shows_each_commands_help_under_its_own_heading(
        self, app: typer.Typer
    ) -> None:
        listing = render_help(app)

        assert "$ boilerplate --help" in listing
        section = listing.split("$ boilerplate config show --help")[1]
        assert "Show the settings." in section
        assert "--verbose" in section

    def test_is_plain_text_where_typer_forces_styling(
        self, app: typer.Typer, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr("typer.rich_utils.FORCE_TERMINAL", True)

        assert "\x1b" not in render_help(app)

    def test_raises_when_a_help_screen_fails(self) -> None:
        broken = typer.Typer(context_settings={"help_option_names": ["--aid"]})

        @broken.command()
        def run() -> None:
            """Run."""

        with pytest.raises(RuntimeError, match="boilerplate --help"):
            render_help(broken)
