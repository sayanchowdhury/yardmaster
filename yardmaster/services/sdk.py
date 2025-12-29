"""SDK version detection (heuristic placeholder)."""

from __future__ import annotations

from yardmaster.core.version import Version


class SDKService:
    def __init__(self, seed_sdk_offset: int = 1000) -> None:
        self.seed_sdk_offset = seed_sdk_offset

    def detect_sdk_for_release(self, release_version: Version) -> str:
        sdk_major = max(0, release_version.epoch - self.seed_sdk_offset)
        return f"{sdk_major}.0.0"
