"""Validation logic"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence

from yardmaster.core.version import Channel


@dataclass(frozen=True, slots=True)
class ValidationResult:
    ok: bool
    warnings: List[str]
    errors: List[str]


class ReleaseValidator:
    def validate_unique_channels(self, specs: Sequence["ReleaseSpec"]) -> ValidationResult:
        seen: set[Channel] = set()
        warnings: List[str] = []
        errors: List[str] = []
        for spec in specs:
            if spec.channel in seen:
                errors.append(f"Duplicate channel specified: {spec.channel.value}")
            seen.add(spec.channel)
        return ValidationResult(ok=not errors, warnings=warnings, errors=errors)

    def validate_version_progression(self, specs: Sequence["ReleaseSpec"]) -> ValidationResult:
        warnings: List[str] = []
        errors: List[str] = []
        for spec in specs:
            if spec.version.epoch < 1000:
                warnings.append(f"Version '{spec.version}' for {spec.channel.value} looks unusually low.")
        return ValidationResult(ok=True, warnings=warnings, errors=errors)
