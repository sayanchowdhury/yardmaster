"""Retag CLI command"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import click
from rich.console import Console

from yardmaster.core.release import ReleaseManager

console = Console()


@click.command(help="Retag a release: CHANNEL:VERSION")
@click.argument("spec", nargs=1, required=True)
@click.option("--dry-run", is_flag=True, help="Show what would be done")
@click.option("--force", is_flag=True, help="Force retag (delete existing tag)")
@click.option("--scripts-ref", type=str, default=None, help="Specific scripts commit")
@click.option("--overlay-ref", type=str, default=None, help="Specific overlay commit")
@click.option("--portage-ref", type=str, default=None, help="Specific portage commit")
@click.option("-c", "--config", type=click.Path(exists=True, path_type=Path), default=".yardmaster.yaml")
@click.option("-v", "--verbose", is_flag=True, help="Verbose output")
def retag_command(
    spec: str,
    dry_run: bool,
    force: bool,
    scripts_ref: Optional[str],
    overlay_ref: Optional[str],
    portage_ref: Optional[str],
    config: Path,
    verbose: bool,
) -> None:
    _ = config
    _ = verbose
    parsed = ReleaseManager.parse_specs([spec])
    console.print(
        f"Retag request: {parsed[0].channel.value}:{parsed[0].version} force={force} dry_run={dry_run}"
    )
    if scripts_ref or overlay_ref or portage_ref:
        console.print(f"Refs: scripts={scripts_ref} overlay={overlay_ref} portage={portage_ref}")
