"""Command-line interface for Yardmaster"""

from __future__ import annotations

import sys
from pathlib import Path

import click
from rich.console import Console

from yardmaster import __version__
from yardmaster.config import load_config
from yardmaster.commands.release import release_command
from yardmaster.commands.retag import retag_command
from yardmaster.commands.status import status_command
from yardmaster.utils.logger import setup_logger

console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="yardmaster")
@click.option(
    "-c",
    "--config",
    type=click.Path(exists=True, path_type=Path),
    default=".yardmaster.yaml",
    help="Configuration file path",
)
@click.option("-v", "--verbose", is_flag=True, help="Verbose output")
@click.pass_context
def cli(ctx: click.Context, config: Path, verbose: bool) -> None:
    """🚂 Yardmaster - Flatcar Container Linux Release Management Tool"""
    ctx.ensure_object(dict)

    try:
        ctx.obj["config"] = load_config(config)
    except FileNotFoundError:
        console.print(f"[red]Error: Config file not found: {config}[/red]")
        console.print("Run [cyan]yardmaster init[/cyan] to create a config file")
        sys.exit(1)

    ctx.obj["verbose"] = verbose
    log_level = "DEBUG" if verbose else ctx.obj["config"].logging.level
    setup_logger(log_level, fmt=ctx.obj["config"].logging.format)


@cli.command()
@click.option("--force", is_flag=True, help="Overwrite existing config")
def init(force: bool) -> None:
    """Initialize Yardmaster configuration"""
    config_path = Path(".yardmaster.yaml")
    if config_path.exists() and not force:
        console.print(f"[yellow]Config file already exists: {config_path}[/yellow]")
        console.print("Use --force to overwrite")
        return

    config_path.write_text(CONFIG_TEMPLATE, encoding="utf-8")
    console.print(f"[green]✓[/green] Created config file: {config_path}")
    console.print("Edit the file to customize settings")


cli.add_command(release_command, name="release")
cli.add_command(retag_command, name="retag")
cli.add_command(status_command, name="status")


def main() -> None:
    cli(obj={})


CONFIG_TEMPLATE = r"""# Yardmaster Configuration File
# This file configures the behavior of the Flatcar release management tool

# Repository settings
repositories:
  scripts: https://github.com/flatcar/scripts.git
  coreos_overlay: https://github.com/flatcar/coreos-overlay.git
  portage_stable: https://github.com/flatcar/portage-stable.git

# Local paths
paths:
  build_scripts: ./flatcar-build-scripts
  workspace: ~/.yardmaster/workspace

# Jenkins configuration
jenkins:
  url: http://jenkins.infra.kinvolk.io:8080
  username: ${JENKINS_USER}
  token: ${JENKINS_TOKEN}
  jobs:
    sdk: container/sdk
    packages: container/packages_all_arches
    release: container/release
  pipeline_branch: flatcar-master

# Channel configuration
channels:
  alpha:
    release_url: https://alpha.release.flatcar-linux.net
    description: "Alpha channel - bleeding edge"
  beta:
    release_url: https://beta.release.flatcar-linux.net
    description: "Beta channel - testing"
  stable:
    release_url: https://stable.release.flatcar-linux.net
    description: "Stable channel - production ready"
  lts:
    release_url: https://lts.release.flatcar-linux.net
    description: "LTS channel - long term support"

# GPG signing configuration
gpg:
  enabled: true
  key_id: ${GPG_KEY_ID}
  keyring_path: os/keyring
  keyserver: https://keys.openpgp.org

# SDK configuration
sdk:
  auto_detect: true
  fallback_strategy: major_version
  seed_sdk_offset: 1000  # Previous major - 1000

# Validation rules
validation:
  check_version_progression: true
  require_unique_channels: true
  warn_on_downgrade: true
  check_sdk_compatibility: true

# Logging configuration
logging:
  level: INFO
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: ~/.yardmaster/yardmaster.log
  console_format: pretty  # pretty, simple, json

# Behavior settings
behavior:
  default_dry_run: false
  auto_confirm: false
  parallel_builds: false
  retry_failed_commands: 3
  command_timeout: 300  # seconds

# Network settings
network:
  timeout: 30
  retries: 3
  verify_ssl: true
"""


if __name__ == "__main__":
    main()
