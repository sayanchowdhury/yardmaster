"""Retag CLI command"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import click
from rich.console import Console

from yardmaster.config import load_config
from yardmaster.core.release import ReleaseManager

console = Console()


@click.command(help="Retag a release: CHANNEL:VERSION")
@click.argument("spec", nargs=1, required=True)
@click.option("--force", is_flag=True, help="Force retag (delete existing tag)")
@click.option("--scripts-ref", type=str, default=None, help="Specific scripts commit")
@click.option("--overlay-ref", type=str, default=None, help="Specific overlay commit")
@click.option("--portage-ref", type=str, default=None, help="Specific portage commit")
@click.option("-c", "--config", type=click.Path(exists=True, path_type=Path), default=".yardmaster.yaml")
@click.option("-v", "--verbose", is_flag=True, help="Verbose output")
def retag_command(
    spec: str,
    force: bool,
    scripts_ref: Optional[str],
    overlay_ref: Optional[str],
    portage_ref: Optional[str],
    config: Path,
    verbose: bool,
) -> None:
    _cfg = load_config(config)
    _manager = ReleaseManager(_cfg, dry_run=False, verbose=verbose)
    parsed = _manager.parse_specs([spec])
    console.print(f"Retag request: {parsed[0].channel.value}:{parsed[0].version} force={force}")
    if scripts_ref or overlay_ref or portage_ref:
        console.print(f"Refs: scripts={scripts_ref} overlay={overlay_ref} portage={portage_ref}")
