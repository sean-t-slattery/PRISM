"""PRISM-research vertical: offline-only advisory agents.

Hard constraint: PRISM-research must not call Kalshi APIs or ingest raw live feeds.
It may only receive redacted summaries via prism-director routing, and it may only
export frozen artifacts via a director-mediated artifact boundary.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional


@dataclass
class ResearchArtifactExporterAgent:
    """Produces frozen, versioned artifacts (immutable once published).

    Output: FrozenArtifact references (artifact_id + checksum) only.
    """


@dataclass
class ResearchSanityCheckAgent:
    """Consumes redacted summaries and returns advisory flags.

    Input: RedactedDiagnosticsSummary only (no raw trades/orderbook).
    Output: ResearchAdvisory.
    """
