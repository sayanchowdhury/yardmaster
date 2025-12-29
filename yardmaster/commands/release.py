"""Release CLI command"""

from __future__ import annotations

from pathlib import Path
from typing import List

import click

from yardmaster.config import load_config
from yardmaster.core.release import ReleaseManager


@click.command(help="Release one or more channels: CHANNEL:VERSION ...")
@click.argument("specs", nargs=-1, required=True)
@click.option("--dry-run", is_flag=True, help="Show what would be done")
@click.option("--force", is_flag=True, help="Force tag creation even if exists")
@click.option("--skip-jenkins", is_flag=True, help="Skip Jenkins build trigger")
@click.option("-c", "--config", type=click.Path(exists=True, path_type=Path), default=".yardmaster.yaml")
@click.option("-v", "--verbose", is_flag=True, help="Verbose output")
def release_command(
    specs: List[str],
    dry_run: bool,
    force: bool,
    skip_jenkins: bool,
    config: Path,
    verbose: bool,
) -> None:
    cfg = load_config(config)
    manager = ReleaseManager(cfg, dry_run=dry_run, verbose=verbose)
    parsed = manager.parse_specs(specs)
    manager.release(parsed, force=force, skip_jenkins=skip_jenkins)
