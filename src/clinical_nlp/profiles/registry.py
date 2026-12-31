"""Domain profile registry. v1 accepts only the human profile."""

from __future__ import annotations

from dataclasses import dataclass


class ProfileError(ValueError):
    """Raised when a requested domain profile is unavailable."""


@dataclass(frozen=True)
class DomainProfile:
    name: str
    subject_kind: str
    terminology_system: str


HUMAN_PROFILE = DomainProfile(
    name="human",
    subject_kind="human",
    terminology_system="synthetic-acs",
)


def get_profile(name: str) -> DomainProfile:
    if name == "human":
        return HUMAN_PROFILE
    raise ProfileError(
        f"profile {name!r} is not available in v1; only 'human' is registered"
    )
