"""Command-line interface.

Exit codes: 0 = pass, 1 = drift found, 2 = setup or input error.
"""

from __future__ import annotations

from enum import IntEnum
from pathlib import Path
from typing import Annotated

import typer
from pydantic import ValidationError

from lockframe import __version__
from lockframe.config import EXAMPLE_CONFIG, load_config, load_waivers
from lockframe.models import load_registry


class Exit(IntEnum):
    PASS = 0
    DRIFT = 1
    ERROR = 2


app = typer.Typer(
    name="lockframe",
    help="Measured continuity checks for AI-generated video.",
    no_args_is_help=True,
    add_completion=False,
)

ConfigOption = Annotated[
    Path, typer.Option("--config", "-c", help="Path to lockframe.yaml", dir_okay=False)
]


@app.command()
def version() -> None:
    """Print the Lockframe version."""
    typer.echo(__version__)


@app.command()
def init(
    path: Annotated[Path, typer.Argument(help="Where to write the example bible")] = Path(
        "lockframe.yaml"
    ),
    force: Annotated[bool, typer.Option(help="Overwrite an existing file")] = False,
) -> None:
    """Write an example character bible to start from."""
    if path.exists() and not force:
        typer.echo(f"{path} already exists. Use --force to overwrite.", err=True)
        raise typer.Exit(Exit.ERROR)
    path.write_text(EXAMPLE_CONFIG, encoding="utf-8")
    typer.echo(f"Wrote {path}. Add reference images, then run: lockframe validate")


@app.command()
def validate(config: ConfigOption = Path("lockframe.yaml")) -> None:
    """Check the bible and waivers files, and that every reference image exists."""
    try:
        cfg = load_config(config)
        waivers = load_waivers(config.parent / "lockframe.waivers.yaml")
    except FileNotFoundError:
        typer.echo(f"Config not found: {config}", err=True)
        raise typer.Exit(Exit.ERROR) from None
    except ValidationError as err:
        typer.echo(f"Config is invalid:\n{err}", err=True)
        raise typer.Exit(Exit.ERROR) from None

    missing = cfg.missing_refs(config.parent)
    looks = sum(len(c.looks) for c in cfg.characters)
    typer.echo(
        f"{cfg.project}: {len(cfg.characters)} characters, {looks} looks, "
        f"{len(waivers.waivers)} waivers, mode={cfg.mode}"
    )
    if missing:
        typer.echo(f"{len(missing)} reference images are missing:", err=True)
        for path in missing:
            typer.echo(f"  {path}", err=True)
        raise typer.Exit(Exit.ERROR)
    typer.echo("Config OK.")


@app.command()
def doctor() -> None:
    """List every model with its license and whether its hash is pinned."""
    specs = load_registry()
    width = max(len(s.id) for s in specs)
    for spec in specs:
        pin = "pinned" if spec.pinned else "NOT PINNED"
        commercial = "commercial use ok" if spec.commercial_use else "non-commercial"
        typer.echo(f"{spec.id:<{width}}  {spec.license:<11} {commercial:<17} {pin}")
    unpinned = [s.id for s in specs if not s.pinned]
    if unpinned:
        typer.echo(f"\n{len(unpinned)} models are not pinned yet and will not load.", err=True)


@app.command()
def check(
    clips: Annotated[Path, typer.Argument(help="Folder of clips to check", file_okay=False)],
    config: ConfigOption = Path("lockframe.yaml"),
    out: Annotated[
        Path, typer.Option("--out", "-o", help="Folder for report.json and the viewer")
    ] = Path("lockframe-report"),
) -> None:
    """Score every shot against the bible and write a report. (Arrives in Milestone 2.)"""
    _ = out  # used once the pipeline lands
    validate(config)
    if not clips.is_dir():
        typer.echo(f"Clips folder not found: {clips}", err=True)
        raise typer.Exit(Exit.ERROR)
    typer.echo(
        "The video pipeline (shots, detection, embeddings) arrives in Milestone 2. "
        "Config and scoring core are ready.",
        err=True,
    )
    raise typer.Exit(Exit.ERROR)
