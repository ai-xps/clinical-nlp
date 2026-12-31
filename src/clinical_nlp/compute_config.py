"""Detect local silicon and return a conservative runtime profile."""

from __future__ import annotations

import platform
from dataclasses import dataclass


@dataclass(frozen=True)
class ComputeConfig:
    system: str
    machine: str
    processor: str
    profile: str
    device: str
    notes: str


def get_compute_config() -> ComputeConfig:
    """Verify architecture before any model or numeric workload.

    Extraction and Naive Bayes training are CPU-only. The profile still records
    the node so later local-model work can choose a quantisation target without guessing.
    """
    system = platform.system()
    machine = platform.machine().lower()
    processor = platform.processor() or "unknown"
    apple_arm = system == "Darwin" and machine in {"arm64", "aarch64"}
    if apple_arm:
        return ComputeConfig(
            system=system,
            machine=machine,
            processor=processor,
            profile="apple_silicon",
            device="mps_or_cpu",
            notes="Prefer higher local quants later; fall back to CPU if MPS fails.",
        )
    return ComputeConfig(
        system=system,
        machine=machine,
        processor=processor,
        profile="intel_or_windows",
        device="cpu",
        notes="Prefer stability. Local extraction does not download model weights.",
    )
