"""Run KALSHI_MARKET_DISCOVERY_AND_SELECTION (read-only).

Writes:
- runs/<run_id>/market_discovery/raw_markets.json
- runs/<run_id>/market_discovery/filtered_markets.json
- runs/<run_id>/market_discovery/market_scores.csv
- runs/<run_id>/market_discovery/selected_markets.json
- runs/<run_id>/market_discovery/DISCOVERY_REPORT.md

Requires env:
- KALSHI_KEY_ID
- KALSHI_PRIVATE_KEY_PATH (/secrets/kalshi_private_key.pem)

No trading.
"""

from __future__ import annotations

import argparse
import os
from datetime import datetime, timezone

from src.prism_director.market_discovery.workflow import MarketDiscoveryConfig, run_kalshi_market_discovery


def _default_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def main() -> None:
    p = argparse.ArgumentParser(description="Discover and rank Kalshi markets for PRISM live testing.")
    p.add_argument("--run-id", default=_default_run_id())
    p.add_argument("--out-root", default="runs")
    p.add_argument("--volume-threshold", type=float, default=500.0)
    p.add_argument("--max-spread", type=float, default=0.25)
    p.add_argument("--min-hours-to-close", type=float, default=48.0)
    p.add_argument("--max-markets", type=int, default=10)
    args = p.parse_args()

    # Fail-fast: file-based secret required.
    pem_path = os.environ.get("KALSHI_PRIVATE_KEY_PATH")
    if pem_path != "/secrets/kalshi_private_key.pem":
        raise SystemExit("KALSHI_PRIVATE_KEY_PATH must be /secrets/kalshi_private_key.pem")
    if not os.access(pem_path, os.R_OK):
        raise SystemExit("Kalshi private key PEM is missing/unreadable")

    cfg = MarketDiscoveryConfig(
        run_id=args.run_id,
        out_root=args.out_root,
        volume_threshold=args.volume_threshold,
        max_spread=args.max_spread,
        min_hours_to_close=args.min_hours_to_close,
        max_markets=args.max_markets,
    )

    selected = run_kalshi_market_discovery(cfg=cfg)
    print("selected_market_ids=", ",".join(selected))


if __name__ == "__main__":
    main()
