"""Event → Evidence mapping (explicit + versioned).

The director boundary expects EvidenceUpdate messages with (y_eff, n_eff).
This mapping converts trade and (optionally) best bid/ask snapshots into
bounded effective counts.

Supported normalized event shapes (best-effort):
- trade: {type:"trade", t, side:"YES"|"NO", price, quantity}
- snapshot: {type:"snapshot", t, best_bid, best_ask}

Invariants:
- quantities non-negative
- price normalized to probability scale in [0,1]
- malformed events are counted as errors, not fatal

Versioning:
- increment MAPPING_VERSION if semantics change.
"""

from __future__ import annotations

from typing import Any, Dict, Iterable, Mapping, Tuple


MAPPING_VERSION = "2.0"


def _price_to_prob(p: Any) -> float:
    """Normalize price into [0,1].

    Accepts:
    - already probability in [0,1]
    - cents in [0,100]
    - integer basis points in [0,10000] (rare)

    Raises ValueError if cannot normalize.
    """

    if not isinstance(p, (int, float)):
        raise ValueError("price not numeric")
    pf = float(p)
    if 0.0 <= pf <= 1.0:
        return pf
    if 0.0 <= pf <= 100.0:
        return pf / 100.0
    if 0.0 <= pf <= 10000.0:
        return pf / 10000.0
    raise ValueError("price out of range")


def batch_to_effective_counts(events: Iterable[Mapping[str, Any]]) -> Tuple[float, float, Dict[str, Any]]:
    """Aggregate a batch of events into (y_eff, n_eff).

    Conservative mapping (live-ready):
    - For trades, count quantity as n_eff.
      *If side==YES* → y_eff += qty.
      *If side==NO*  → y_eff += 0.
    - Snapshots currently contribute only to feature_summary (spread/levels), not counts.

    Returns (y_eff, n_eff, feature_summary).
    """

    y_eff = 0.0
    n_eff = 0.0
    n_bad = 0
    n_trade = 0
    n_snapshot = 0
    last_mid = None
    last_spread = None

    for ev in events:
        et = ev.get("type")
        if et == "trade":
            side = ev.get("side")
            qty = ev.get("quantity") if "quantity" in ev else ev.get("size")
            try:
                qtyf = float(qty)
                if qtyf < 0:
                    raise ValueError("negative qty")
            except Exception:
                n_bad += 1
                continue

            # Price is optional for counts but useful for guardrails/features.
            price = ev.get("price")
            if price is not None:
                try:
                    _ = _price_to_prob(price)
                except Exception:
                    n_bad += 1
                    continue

            if side not in {"YES", "NO"}:
                n_bad += 1
                continue

            n_trade += 1
            n_eff += qtyf
            if side == "YES":
                y_eff += qtyf

        elif et in {"snapshot", "orderbook", "best_bid_ask"}:
            # Best-effort snapshot parsing.
            try:
                bid = _price_to_prob(ev.get("best_bid")) if ev.get("best_bid") is not None else None
                ask = _price_to_prob(ev.get("best_ask")) if ev.get("best_ask") is not None else None
                if bid is not None and ask is not None and ask >= bid:
                    last_mid = 0.5 * (bid + ask)
                    last_spread = ask - bid
            except Exception:
                n_bad += 1
                continue
            n_snapshot += 1

        elif et == "heartbeat":
            # Ignore for evidence counts; used for staleness detection.
            continue
        else:
            n_bad += 1
            continue

    if y_eff < 0 or n_eff < 0 or y_eff > n_eff:
        # Should never happen; treat as fatal invariant failure.
        raise ValueError("Evidence invariants violated")

    feature_summary: Dict[str, Any] = {
        "mapping_version": MAPPING_VERSION,
        "n_trade": n_trade,
        "n_snapshot": n_snapshot,
        "n_bad": n_bad,
        "last_mid": last_mid,
        "last_spread": last_spread,
        "n_eff": n_eff,
        "y_eff": y_eff,
    }

    return y_eff, n_eff, feature_summary
