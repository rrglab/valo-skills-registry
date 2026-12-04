"""Canonical GET SKILL resolver.

Discovery and resolution only. This module never grants authority or executes a skill.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re
from typing import Iterable, Mapping, Sequence


class GetSkillStatus(str, Enum):
    HAVE = "HAVE"
    AVAILABLE = "AVAILABLE"
    CANDIDATES = "CANDIDATES"
    GAP = "GAP"


@dataclass(frozen=True)
class SkillRecord:
    skill_id: str
    version: str
    provides: tuple[str, ...]
    source: str
    digest: str
    loaded: bool = False
    admitted: bool = True
    authority_effect: str = "NONE"

    def __post_init__(self) -> None:
        if self.authority_effect != "NONE":
            raise ValueError("SKILL_AUTHORITY_EFFECT_FORBIDDEN")
        if not self.skill_id or not self.version or not self.source:
            raise ValueError("SKILL_PROVENANCE_INCOMPLETE")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", self.digest):
            raise ValueError("SKILL_PROVENANCE_INCOMPLETE")


@dataclass(frozen=True)
class GetSkillRequest:
    need: str
    mission_id: str | None = None
    constraints: tuple[str, ...] = ()


@dataclass(frozen=True)
class GetSkillResult:
    status: GetSkillStatus
    need: str
    mission_id: str | None
    candidates: tuple[SkillRecord, ...] = ()
    authority_effect: str = "NONE"
    constraints: tuple[str, ...] = ()

    @property
    def selected(self) -> SkillRecord | None:
        return self.candidates[0] if len(self.candidates) == 1 else None

    def capability_scout_request(self) -> Mapping[str, object] | None:
        if self.status is not GetSkillStatus.GAP:
            return None
        return {
            "kind": "CapabilityGap",
            "need": self.need,
            "mission_id": self.mission_id,
            "constraints": self.constraints,
            "authorityEffect": "NONE",
        }


def get_skill(request: GetSkillRequest, catalog: Iterable[SkillRecord]) -> GetSkillResult:
    """Resolve an exact declared capability without scope broadening."""
    if request.constraints:
        return GetSkillResult(GetSkillStatus.GAP, request.need, request.mission_id, constraints=request.constraints)
    matches = sorted(
        (s for s in catalog if s.admitted and request.need in s.provides),
        key=lambda s: (s.skill_id, s.version, s.source, s.digest),
    )
    if not matches:
        return GetSkillResult(GetSkillStatus.GAP, request.need, request.mission_id)
    if len(matches) > 1:
        return GetSkillResult(GetSkillStatus.CANDIDATES, request.need, request.mission_id, tuple(matches))
    skill = matches[0]
    status = GetSkillStatus.HAVE if skill.loaded else GetSkillStatus.AVAILABLE
    return GetSkillResult(status, request.need, request.mission_id, (skill,))


__all__ = [
    "GetSkillRequest", "GetSkillResult", "GetSkillStatus", "SkillRecord", "get_skill"
]
