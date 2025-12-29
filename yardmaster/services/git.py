"""Git operations (placeholder implementation)."""

from __future__ import annotations

import logging

logger = logging.getLogger("yardmaster")


class GitService:
    def prepare_release_branch(self, channel: str, version: str, dry_run: bool = False) -> None:
        msg = f"Prepare git branch for {channel}:{version}"
        if dry_run:
            logger.info("[dry-run] %s", msg)
            return
        logger.info("%s (not yet implemented)", msg)
