"""Run the LIVE_KALSHI_PRISM_TEST workflow (mock-first).

This script intentionally does NOT connect to Kalshi. It validates the director
workflow wiring, isolation policy enforcement, schema validation, streaming
posterior updates, and artifact writing.

To add real Kalshi connectivity, implement prism_kalshi connectors that emit
MarketEventBatch messages and keep secrets in env/secret-store.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

# Ensure repo root is on sys.path so `src.*` namespace imports resolve when run as a script.
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.prism_director.live_kalshi.artifacts import RunArtifactWriter
from src.prism_director.live_kalshi.workflow import LiveKalshiWorkflowConfig, run_live_kalshi_prism_test
from src.prism_director.workflows.registry import WORKFLOWS


def _default_run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run LIVE_KALSHI_PRISM_TEST (mock-first).")
    parser.add_argument("--run-id", default=_default_run_id())
    parser.add_argument("--markets", default="DEMO1,DEMO2", help="Comma-separated market ids")
    parser.add_argument("--out-root", default="runs")
    parser.add_argument("--max-batches", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=50)
    parser.add_argument("--mock", action="store_true", default=True)
    parser.add_argument("--no-mock", dest="mock", action="store_false")
    parser.add_argument(
        "--fixture-path",
        default=None,
        help="JSONL fixture stream (used when --mock). Defaults to sample_market_events.jsonl",
    )
    args = parser.parse_args()

    wf = WORKFLOWS["LIVE_KALSHI_PRISM_TEST"]
    cfg = LiveKalshiWorkflowConfig(
        run_id=args.run_id,
        workflow_name=wf.name,
        market_ids=[m.strip() for m in args.markets.split(",") if m.strip()],
        batch_size=args.batch_size,
        max_batches=args.max_batches,
        mock=bool(args.mock),
        fixture_path=args.fixture_path,
    )

    result = run_live_kalshi_prism_test(router=wf.router, cfg=cfg)

    writer = RunArtifactWriter(repo_root=os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    out_dir = writer.write_run_artifacts(
        run_id=cfg.run_id,
        workflow_name=wf.name,
        config_snapshot={"knobs": wf.knobs, "markets": cfg.market_ids},
        per_market_posterior_rows=result["per_market_timeseries"],
        per_market_diagnostics=result["per_market_diagnostics"],
        metrics_rows=result["metrics_rows"],
        incidents=result["incidents"],
        out_root=args.out_root,
    )

    print(json.dumps({"status": "ok", "workflow": wf.name, "run_id": cfg.run_id, "out_dir": out_dir}, indent=2))


if __name__ == "__main__":
    main()
