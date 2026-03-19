"""Run KALSHI_MARKET_DISCOVERY_AND_SELECTION (read-only).

Writes:
- runs/<run_id>/market_discovery/raw_markets.json
- runs/<run_id>/market_discovery/filtered_markets.json
- runs/<run_id>/market_discovery/market_scores.csv
- runs/<run_id>/market_discovery/selected_markets.json
- runs/<run_id>/market_discovery/DISCOVERY_REPORT.md

Requires env (demo-safe preferred):
- KALSHI_ENV=demo
- KALSHI_DEMO_API_KEY_ID
- KALSHI_DEMO_PRIVATE_KEY_PATH

No trading.
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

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

    # Fail-fast: require explicit demo mode and readable private key path.
    if os.environ.get("KALSHI_ENV", "").strip().lower() != "demo":
        raise SystemExit("KALSHI_ENV must be demo for this discovery flow")

    pem_path = os.environ.get("KALSHI_DEMO_PRIVATE_KEY_PATH", "")
    if not pem_path:
        raise SystemExit("KALSHI_DEMO_PRIVATE_KEY_PATH is required")
    if not os.access(pem_path, os.R_OK):
        raise SystemExit("Kalshi demo private key PEM is missing/unreadable")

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
