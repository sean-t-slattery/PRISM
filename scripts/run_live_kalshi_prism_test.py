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
    parser.add_argument("--mock", action="store_true", default=True, help="Use fixture stream (default)")
    parser.add_argument("--live", action="store_true", default=False, help="Enable real read-only connector (requires env vars)")
    parser.add_argument("--no-mock", dest="mock", action="store_false", help="Alias for --live (use real connector)")
    parser.add_argument(
        "--fixture-path",
        default=None,
        help="JSONL fixture stream (used when --mock). Defaults to sample_market_events.jsonl",
    )
    parser.add_argument("--max-runtime-s", default=None, type=float, help="Stop after N seconds (live mode safety)")
    parser.add_argument("--market-filter", default=None, help="Optional future: YAML/JSON filter for list_markets")
    args = parser.parse_args()

    # If user explicitly disables mock, treat as live.
    if args.mock is False:
        args.live = True

    if args.live:
        env = os.environ.get("KALSHI_ENV", "").strip().lower()
        if env != "demo":
            raise SystemExit("Live connector mode is restricted to KALSHI_ENV=demo in this integration pass")

    wf = WORKFLOWS["LIVE_KALSHI_PRISM_TEST"]
    infra = wf.knobs.get("infra_services", {})
    cfg = LiveKalshiWorkflowConfig(
        run_id=args.run_id,
        workflow_name=wf.name,
        market_ids=[m.strip() for m in args.markets.split(",") if m.strip()],
        batch_size=args.batch_size,
        max_batches=args.max_batches,
        mock=bool(args.mock),
        live=bool(args.live),
        fixture_path=args.fixture_path,
        max_runtime_s=args.max_runtime_s,
        guardrails=wf.knobs.get("pause_thresholds", {}),
        kill_switch_path=infra.get("kill_switch_path", "data/live_kalshi/infra/global_kill_switch.json"),
        state_store_path=infra.get("state_store_path", "data/live_kalshi/infra/live_state_store.json"),
        paper_orders_path=infra.get("paper_orders_path", "data/live_kalshi/infra/paper_orders.jsonl"),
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

    # Stage 3 extras: run manifest + friendly note + live_metrics alias + quote snapshots.
    try:
        import shutil
        from datetime import datetime, timezone
        import subprocess

        run_root = os.path.dirname(out_dir)  # runs/<run_id>
        # run_manifest.json
        manifest_path = os.path.join(run_root, "run_manifest.json")
        try:
            git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO_ROOT).decode("utf-8").strip()
        except Exception:
            git_commit = "UNKNOWN"

        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "workflow": wf.name,
                    "run_id": cfg.run_id,
                    "created_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
                    "git_commit": git_commit,
                    "mode": "live" if cfg.live else "mock",
                    "markets": cfg.market_ids,
                    "artifacts_dir": out_dir,
                    "read_only": True,
                    "no_trading": True,
                },
                f,
                indent=2,
            )

        # live_metrics.csv alias
        src_metrics = os.path.join(out_dir, "metrics_aggregated.csv")
        dst_metrics = os.path.join(out_dir, "live_metrics.csv")
        if os.path.exists(src_metrics) and not os.path.exists(dst_metrics):
            shutil.copyfile(src_metrics, dst_metrics)

        # optional microstructure snapshots for Stage 7
        quote_rows = result.get("quote_rows", [])
        if quote_rows:
            q_path = os.path.join(out_dir, "orderbook_best_quotes.jsonl")
            with open(q_path, "w", encoding="utf-8") as qf:
                for r in quote_rows:
                    qf.write(json.dumps(r, sort_keys=True) + "\n")

        # RUN_NOTE.md
        note_path = os.path.join(run_root, "RUN_NOTE.md")
        with open(note_path, "w", encoding="utf-8") as f:
            f.write(f"# RUN_NOTE\n\n")
            f.write(f"- workflow: {wf.name}\n")
            f.write(f"- run_id: {cfg.run_id}\n")
            f.write(f"- mode: {'live' if cfg.live else 'mock'}\n")
            f.write(f"- markets: {', '.join(cfg.market_ids)}\n")
            f.write(f"- artifacts: {out_dir}\n")
            f.write(f"- quote_snapshots: {len(quote_rows)}\n")
            f.write("\nStatement: Read-only; no trading executed.\n")

    except Exception:
        pass

    # Director-owned reporting + optional email.
    try:
        from src.prism_director.reporting.report_builder import ReportBuildError, build_apa_report

        template = os.path.join(REPO_ROOT, "src", "prism_director", "reporting", "apa_template.tex")
        paths = build_apa_report(run_dir=out_dir, template_path=template)

        try:
            from src.prism_director.reporting.email_sender import send_report_email

            # events_processed is not explicitly tracked yet; approximate from metrics rows.
            send_report_email(run_id=cfg.run_id, pdf_path=paths.pdf_path, markets_tested=len(cfg.market_ids), events_processed=len(result["metrics_rows"]))
        except Exception:
            pass

    except Exception:
        # Do not crash the run if report/email fails.
        pass

    print(json.dumps({"status": "ok", "workflow": wf.name, "run_id": cfg.run_id, "out_dir": out_dir, "infra": result.get("infra", {})}, indent=2))


if __name__ == "__main__":
    main()
