#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def main() -> None:
    p = argparse.ArgumentParser(description="Kalshi demo auth verification (signed GET)")
    p.add_argument("--run-id", default=f"kalshi-demo-auth-{now_id()}")
    p.add_argument("--out-root", default="runs")
    args = p.parse_args()

    if os.environ.get("KALSHI_ENV", "").strip().lower() != "demo":
        raise SystemExit("KALSHI_ENV must be demo")

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_auth"
    run_dir.mkdir(parents=True, exist_ok=True)

    client = KalshiRestClient(require_auth=True)

    try:
        client.ensure_auth()
        payload = client.get_portfolio_balance()
        result = {
            "run_id": args.run_id,
            "env": "demo",
            "base_url": client.base_url,
            "endpoint": "/portfolio/balance",
            "auth_verified": True,
            "response_keys": sorted(list(payload.keys()))[:20],
        }
    except Exception as exc:
        result = {
            "run_id": args.run_id,
            "env": "demo",
            "base_url": client.base_url,
            "endpoint": "/portfolio/balance",
            "auth_verified": False,
            "error": str(exc),
        }

    (run_dir / "auth_verification.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))

    if not result.get("auth_verified"):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
