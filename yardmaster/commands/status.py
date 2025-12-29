"""Status CLI command"""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

import click
from rich.console import Console
from tabulate import tabulate

from yardmaster.config import load_config
from yardmaster.core.version import Channel, Version
from yardmaster.services.sdk import SDKService

console = Console()


@click.command(help="Show channel status.")
@click.argument("channels", nargs=-1, required=False)
@click.option("--show-sdk", is_flag=True, help="Show SDK versions (heuristic)")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON")
@click.option("-c", "--config", type=click.Path(exists=True, path_type=Path), default=".yardmaster.yaml")
def status_command(channels: List[str], show_sdk: bool, as_json: bool, config: Path) -> None:
    cfg = load_config(config)

    selected = [Channel(c) for c in channels] if channels else [Channel(k) for k in cfg.channels.keys()]
    sdk = SDKService(seed_sdk_offset=cfg.sdk.seed_sdk_offset)

    rows = []
    payload = []
    for ch in selected:
        info = cfg.channels[ch.value]
        row = {"channel": ch.value, "release_url": info.release_url, "description": info.description}
        if show_sdk:
            row["sdk"] = sdk.detect_sdk_for_release(Version.parse("4000.0.0"))
        payload.append(row)
        rows.append([row["channel"], row["release_url"], row.get("sdk", ""), row["description"]])

    if as_json:
        console.print(json.dumps(payload, indent=2))
        return

    console.print(tabulate(rows, headers=["Channel", "Release URL", "SDK", "Description"], tablefmt="github"))
