"""Versioned data contracts of the Information Technology Intelligence Atlas.

Two families:
- `ci-platform/*`: sector-neutral contracts every Applied Insight sector atlas publishes, so the unified
  16-sector platform can federate them (sector manifest, observations, knowledge graph).
- adapters for specific counterpart systems, each pinned to the counterpart format it was verified against
  (see contracts/registry.yaml and contracts/VERIFICATION.md).

Every exporter reads only published, public records (the same `public_filter` as the public API).
"""
from .exporters import CONTRACTS, build, validate

__all__ = ["CONTRACTS", "build", "validate"]
