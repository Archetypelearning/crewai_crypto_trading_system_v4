from __future__ import annotations

import json
import sys
from pathlib import Path

import typer
from rich import print

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from crypto_trader.flows.daily_flow import run_daily_flow
from crypto_trader.services.setup_agent import run_setup_checks

app = typer.Typer(no_args_is_help=False, add_completion=False)


@app.command()
def prepare() -> None:
    """Run setup and environment checks."""
    result = run_setup_checks()
    print("[bold green]Setup checks completed[/bold green]")
    print(json.dumps(result, indent=2, default=str))


@app.command()
def daily() -> None:
    """Run one daily setup -> research -> screening -> planning -> risk -> execution cycle."""
    result = run_daily_flow()
    print("[bold green]Daily flow completed[/bold green]")
    print(json.dumps(result, indent=2, default=str))


@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    if ctx.invoked_subcommand is None:
        daily()


if __name__ == "__main__":
    app()
