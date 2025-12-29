"""Core release orchestration"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence

from rich.console import Console

from yardmaster.config import Config
from yardmaster.core.validator import ReleaseValidator
from yardmaster.core.version import Channel, Version
from yardmaster.services.git import GitService
from yardmaster.services.jenkins import JenkinsService
from yardmaster.services.sdk import SDKService

console = Console()


@dataclass(frozen=True, slots=True)
class ReleaseSpec:
    channel: Channel
    version: Version


class ReleaseManager:
    def __init__(self, config: Config, dry_run: bool = False, verbose: bool = False) -> None:
        self.config = config
        self.dry_run = dry_run
        self.verbose = verbose

        self.validator = ReleaseValidator()
        self.git = GitService()
        self.jenkins = JenkinsService(url=config.jenkins.url, username=config.jenkins.username, token=config.jenkins.token)
        self.sdk = SDKService(seed_sdk_offset=config.sdk.seed_sdk_offset)

    @staticmethod
    def parse_specs(values: Sequence[str]) -> List[ReleaseSpec]:
        specs: List[ReleaseSpec] = []
        for v in values:
            if ":" not in v:
                raise ValueError(f"Invalid spec '{v}'. Expected CHANNEL:VERSION.")
            ch_s, ver_s = v.split(":", 1)
            channel = Channel(ch_s.strip())
            version = Version.parse(ver_s.strip())
            specs.append(ReleaseSpec(channel=channel, version=version))
        return specs

    def validate(self, specs: Sequence[ReleaseSpec]) -> None:
        if self.config.validation.require_unique_channels:
            res = self.validator.validate_unique_channels(specs)
            if not res.ok:
                for e in res.errors:
                    console.print(f"[red]Error:[/red] {e}")
                raise RuntimeError("Validation failed")
            for w in res.warnings:
                console.print(f"[yellow]Warning:[/yellow] {w}")

        if self.config.validation.check_version_progression:
            res = self.validator.validate_version_progression(specs)
            for w in res.warnings:
                console.print(f"[yellow]Warning:[/yellow] {w}")

    def release(self, specs: Sequence[ReleaseSpec], force: bool = False, skip_jenkins: bool = False) -> None:
        self.validate(specs)

        console.print("[bold]Yardmaster[/bold] preparing release:")
        for s in specs:
            console.print(f"  • {s.channel.value}: {s.version}")

        if self.dry_run:
            console.print("[cyan]Dry-run[/cyan]: no changes will be made.")

        for s in specs:
            if s.channel.value != "alpha":
                break
            if not s.version.is_major_release():
                break

            console.print(f"[cyan]Prepare[/cyan]: Create Release branch for {s.channel.value} {s.version} -> flatcar-{s.version.epoch}")
            self.git.prepare_release_branch(channel=s.channel.value, version=str(s.version), dry_run=self.dry_run)

        for s in specs:
            sdk_ver = self.sdk.detect_sdk_for_release(s.version)
            if self.verbose:
                console.print(f"  SDK for {s.channel.value}:{s.version} -> {sdk_ver}")

        if not skip_jenkins:
            for s in specs:
                self.jenkins.trigger_release(channel=s.channel.value, version=str(s.version), dry_run=self.dry_run, force=force)

        console.print("[green]✓[/green] Done.")
