"""Core release orchestration"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Dict, List, Sequence

from rich.console import Console

from yardmaster.config import Config
from yardmaster.core.validator import ReleaseValidator
from yardmaster.core.version import Channel, Version
from yardmaster.services.git import GitService
from yardmaster.services.jenkins import JenkinsService
from yardmaster.services.runner import CommandRunner
from yardmaster.services.sdk import SDKService

console = Console()


@dataclass(frozen=True, slots=True)
class ReleaseSpec:
    channel: Channel
    version: Version


@dataclass(frozen=True, slots=True)
class ReleaseStep:
    """A single release step executed in a specific phase."""

    phase: str
    name: str
    action: Callable[["ReleaseManager", Sequence[ReleaseSpec], bool, bool], None]


class ReleaseManager:
    def __init__(self, config: Config, dry_run: bool = False, verbose: bool = False) -> None:
        self.config = config
        self.dry_run = dry_run
        self.verbose = verbose

        self.validator = ReleaseValidator()
        self.git = GitService()
        self.jenkins = JenkinsService(url=config.jenkins.url, username=config.jenkins.username, token=config.jenkins.token)
        self.sdk = SDKService(seed_sdk_offset=config.sdk.seed_sdk_offset)
        self.runner = CommandRunner()
        self.steps = self._build_steps()
        self.steps_by_phase = self._index_steps(self.steps)

    def _build_steps(self) -> List[ReleaseStep]:
        """Build the ordered step list. Insert new steps here to extend the workflow."""
        return [
            ReleaseStep("pre", "prepare_release_branch", ReleaseManager._step_prepare_release_branch),
            ReleaseStep("pre", "trigger_jenkins", ReleaseManager._step_trigger_jenkins),
        ]

    @staticmethod
    def _index_steps(steps: Sequence[ReleaseStep]) -> Dict[str, List[ReleaseStep]]:
        """Group steps by phase for fast lookups."""
        grouped: Dict[str, List[ReleaseStep]] = {}
        for step in steps:
            grouped.setdefault(step.phase, []).append(step)
        return grouped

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
            if self.verbose:
                console.print("[cyan]Validating unique channels[/cyan]")
            res = self.validator.validate_unique_channels(specs)
            if not res.ok:
                for e in res.errors:
                    console.print(f"[red]Error:[/red] {e}")
                raise RuntimeError("Validation failed")
            for w in res.warnings:
                console.print(f"[yellow]Warning:[/yellow] {w}")

        if self.config.validation.check_version_progression:
            if self.verbose:
                console.print("[cyan]Validating version progression[/cyan]")
            res = self.validator.validate_version_progression(specs)
            for w in res.warnings:
                console.print(f"[yellow]Warning:[/yellow] {w}")

    def run(self, specs: Sequence[ReleaseSpec], phase: str, force: bool = False, skip_jenkins: bool = False) -> None:
        """Run release steps for a specific phase ("pre", "post", or "all")."""
        self.validate(specs)

        console.print("[bold]Yardmaster[/bold] preparing release:")
        for s in specs:
            console.print(f"  • {s.channel.value}: {s.version}")

        if self.dry_run:
            console.print("[cyan]Dry-run[/cyan]: no changes will be made.")

        phases = ["pre", "post"] if phase == "all" else [phase]
        for current_phase in phases:
            self._run_steps(current_phase, specs, force=force, skip_jenkins=skip_jenkins)

        console.print("[green]✓[/green] Done.")

    def release(self, specs: Sequence[ReleaseSpec], force: bool = False, skip_jenkins: bool = False) -> None:
        """Backward-compatible entry point that runs both pre and post phases."""
        self.run(specs, phase="all", force=force, skip_jenkins=skip_jenkins)

    def _run_steps(self, phase: str, specs: Sequence[ReleaseSpec], force: bool, skip_jenkins: bool) -> None:
        """Run steps for a single phase."""
        phase_steps = self.steps_by_phase.get(phase, [])
        if not phase_steps:
            if self.verbose:
                console.print(f"[yellow]No {phase} steps configured.[/yellow]")
            return

        for step in phase_steps:
            if self.verbose:
                console.print(f"[cyan]Step[/cyan]: {step.name}")
            step.action(self, specs, force, skip_jenkins)

    # Alpha major releases (stream 0, revision 0) require a new branch based on
    # the epoch. Maintenance releases and non-alpha channels skip this step.
    def _step_prepare_release_branch(
        self,
        specs: Sequence[ReleaseSpec],
        _force: bool,
        _skip_jenkins: bool,
    ) -> None:
        for s in specs:
            if s.channel.value != "alpha":
                continue
            if s.version.stream != 0:
                if self.verbose:
                    console.print("[yellow]Alpha stream is not 0; skipping release branch creation.[/yellow]")
                continue
            if not s.version.is_major_release():
                continue

            branch_name = f"flatcar-{s.version.epoch}"
            script_path = Path(self.config.paths.build_scripts) / "mirror-repos-branch"
            console.print(
                f"[cyan]Prepare[/cyan]: Create Release branch for {s.channel.value} {s.version} -> {branch_name}"
            )
            self.runner.run_mirror_repos_branch(
                script_path=script_path,
                base_branch="main",
                branch_name=branch_name,
                dry_run=self.dry_run,
            )

    def _step_trigger_jenkins(self, specs: Sequence[ReleaseSpec], force: bool, skip_jenkins: bool) -> None:
        """Trigger Jenkins for each spec unless disabled."""
        if skip_jenkins:
            if self.verbose:
                console.print("[yellow]Skipping Jenkins triggers.[/yellow]")
            return
        if self.verbose:
            console.print("[cyan]Triggering Jenkins releases[/cyan]")
        for s in specs:
            self.jenkins.trigger_release(channel=s.channel.value, version=str(s.version), dry_run=self.dry_run, force=force)
            if self.verbose:
                sdk_ver = self.sdk.detect_sdk_for_release(s.version)
                console.print(f"  SDK for {s.channel.value}:{s.version} -> {sdk_ver}")
