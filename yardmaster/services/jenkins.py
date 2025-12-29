"""Jenkins integration (safe placeholder)."""

from __future__ import annotations

import logging
from typing import Optional

logger = logging.getLogger("yardmaster")


class JenkinsService:
    def __init__(self, url: str, username: Optional[str], token: Optional[str]) -> None:
        self.url = url
        self.username = username
        self.token = token

    def trigger_release(self, channel: str, version: str, dry_run: bool = False, force: bool = False) -> None:
        msg = f"Trigger Jenkins release for {channel}:{version} (force={force}) at {self.url}"
        if dry_run:
            logger.info("[dry-run] %s", msg)
            return
        logger.info("%s (not yet implemented)", msg)
