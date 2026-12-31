"""The command class every subcommand uses, and the help rule it shares.

Typer names each option's type in the help, ``<bool>`` for an option that is
on or off. Such an option takes no value, so the type reads as an instruction
to pass one.
"""

from collections.abc import Iterable

from typer.core import TyperCommand, TyperOption

from boilerplate.cli import engine


def hide_flag_types(params: Iterable[object]) -> None:
    """Blank the help's type column for each on/off option.

    An option that sets its own ``metavar`` keeps it.

    Args:
        params: A command's parameters, including the ``--help`` option Typer
            adds.
    """
    for param in params:
        if isinstance(param, TyperOption) and param.is_flag and param.metavar is None:
            param.metavar = ""


class BoilerplateCommand(TyperCommand):
    """Typer command whose help shows no type beside its on/off options."""

    def format_help(self, ctx: engine.Context, formatter: engine.HelpFormatter) -> None:
        """Print the command's help, blanking those types first."""
        hide_flag_types(self.get_params(ctx))
        super().format_help(ctx, formatter)
