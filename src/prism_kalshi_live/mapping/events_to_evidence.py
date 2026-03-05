"""Event → Evidence mapping (explicit + versioned).

The director boundary expects EvidenceUpdate messages with (y_eff, n_eff).
This mapping converts raw-ish trade/orderbook events into effective counts.

Mock-first assumption:
- Trade events include: {market_id, t, side, size}
- side ∈ {"YES","NO"}
- size is non-negative

Versioning:
- increment MAPPING_VERSION if semantics change.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Mapping, Tuple


MAPPING_VERSION = "1.0"


class MappingError(ValueError):
    pass


def batch_to_effective_counts(events: Iterable[Mapping[str, Any]]) -> Tuple[float, float, Dict[str, Any]]:
    """Aggregate a batch of events into (y_eff, n_eff).

    y_eff = effective YES volume
    n_eff = total effective volume
    """

    y = 0.0
    n = 0.0
    n_bad = 0

    for ev in events:
        side = ev.get("side")
        size = ev.get("size")
        if side not in {"YES", "NO"}:
            n_bad += 1
            continue
        if not isinstance(size, (int, float)) or size < 0:
            n_bad += 1
            continue
        size_f = float(size)
        if side == "YES":
            y += size_f
        n += size_f

    if y > n:
        raise MappingError("Invariant violated: y_eff > n_eff")

    features = {
        "mapping_version": MAPPING_VERSION,
        "n_events": int(sum(1 for _ in events)) if False else None,
        "n_bad": int(n_bad),
    }

    # Avoid double-iterating generically; report minimal summary.
    features["n_total_eff"] = n
    features["y_total_eff"] = y

    return y, n, features
