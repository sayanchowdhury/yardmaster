"""Version and channel handling"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Tuple


class Channel(str, Enum):
    alpha = "alpha"
    beta = "beta"
    stable = "stable"
    lts = "lts"


@dataclass(frozen=True, slots=True)
class Version:
    epoch: int
    stream: int
    revision: int = 0

    @classmethod
    def parse(cls, s: str) -> "Version":
        parts = s.strip().split(".")
        if len(parts) != 3:
            raise ValueError(f"Invalid version '{s}'. Expected 3 dot-separated integers.")
        nums = [int(p) for p in parts]
        return cls(nums[0], nums[1], nums[2])

    def is_major_release(self) -> bool:
        if self.revision == 0:
            return True
        return False

    def to_tuple(self) -> Tuple[int, int, int]:
        return (self.epoch, self.stream, self.revision)

    def __str__(self) -> str:
        return f"{self.epoch}.{self.stream}.{self.revision}"
