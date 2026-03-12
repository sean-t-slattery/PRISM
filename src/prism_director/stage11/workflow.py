from __future__ import annotations

import csv
import json
import math
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List

import pandas as pd


@dataclass
class Phase11Config:
    stage3_run_id: str
    runs_root: str = "runs"
    source_csv: str | None = None
    min_trades_support: int = 5
    min_hit_rate: float = 0.50
    severe_hit_rate: float = 0.40
    min_pnl_mean: float = 0.0
    severe_pnl_sum: float = -0.10
    min_health_score: float = 0.0


@dataclass
class StrategyAssessment:
    strategy: str
    n_trades: int
    pnl_sum: float
    pnl_mean: float
    hit_rate: float
    health_score: float
    underperforming: bool
    severity: str
    reasons: List[str]
    action: str


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _safe_float(x: Any, default: float = float("nan")) -> float:
    try:
        return float(x)
    except Exception:
        return default


def _compute_health_score(*, pnl_mean: float, pnl_sum: float, hit_rate: float, n_trades: int) -> float:
    if math.isnan(hit_rate):
        hit_rate = 0.0
    support = min(1.0, max(0.0, n_trades / 50.0))
    return 0.50 * pnl_mean + 0.30 * (hit_rate - 0.5) + 0.15 * pnl_sum + 0.05 * support


def _normalize_strategy_table(df: pd.DataFrame) -> pd.DataFrame:
    cols = set(df.columns)
    required = {"strategy", "n_trades", "pnl_sum", "pnl_mean", "hit_rate"}
    if required.issubset(cols):
        return df.copy()

    remap_required = {"strategy_id", "trades_executed", "realized_pnl", "win_rate"}
    if remap_required.issubset(cols):
        out = pd.DataFrame()
        out["strategy"] = df["strategy_id"].astype(str)
        out["n_trades"] = pd.to_numeric(df["trades_executed"], errors="coerce")
        out["pnl_sum"] = pd.to_numeric(df["realized_pnl"], errors="coerce")
        out["pnl_mean"] = out["pnl_sum"] / out["n_trades"].replace(0, pd.NA)
        out["hit_rate"] = pd.to_numeric(df["win_rate"], errors="coerce")
        return out

    raise RuntimeError(
        "Unsupported Phase 11 source schema. Need strategy/n_trades/pnl_sum/pnl_mean/hit_rate "
        "or strategy_id/trades_executed/realized_pnl/win_rate"
    )


def _assess_strategy(row: Dict[str, Any], cfg: Phase11Config) -> StrategyAssessment:
    strategy = str(row.get("strategy", "UNKNOWN"))
    n_trades = int(_safe_float(row.get("n_trades"), 0.0))
    pnl_sum = _safe_float(row.get("pnl_sum"), 0.0)
    pnl_mean = _safe_float(row.get("pnl_mean"), 0.0)
    hit_rate = _safe_float(row.get("hit_rate"), float("nan"))

    reasons: List[str] = []
    if n_trades < int(cfg.min_trades_support):
        reasons.append(f"low_support:n_trades<{cfg.min_trades_support}")
    if pnl_mean < float(cfg.min_pnl_mean):
        reasons.append(f"negative_expectation:pnl_mean<{cfg.min_pnl_mean}")
    if pnl_sum < 0.0:
        reasons.append("negative_realized_pnl:pnl_sum<0")
    if (not math.isnan(hit_rate)) and hit_rate < float(cfg.min_hit_rate):
        reasons.append(f"weak_hit_rate:hit_rate<{cfg.min_hit_rate}")

    health_score = _compute_health_score(pnl_mean=pnl_mean, pnl_sum=pnl_sum, hit_rate=hit_rate, n_trades=n_trades)
    if health_score < float(cfg.min_health_score):
        reasons.append(f"low_health_score:health_score<{cfg.min_health_score}")

    underperforming = len(reasons) > 0

    severe = (
        pnl_sum <= float(cfg.severe_pnl_sum)
        or ((not math.isnan(hit_rate)) and hit_rate < float(cfg.severe_hit_rate))
        or (pnl_mean < float(cfg.min_pnl_mean) and n_trades >= int(cfg.min_trades_support))
    )

    if not underperforming:
        severity = "none"
        action = "retain"
    elif severe:
        severity = "severe"
        action = "quarantine"
    else:
        severity = "moderate"
        action = "demote"

    return StrategyAssessment(
        strategy=strategy,
        n_trades=n_trades,
        pnl_sum=pnl_sum,
        pnl_mean=pnl_mean,
        hit_rate=hit_rate,
        health_score=health_score,
        underperforming=underperforming,
        severity=severity,
        reasons=reasons,
        action=action,
    )


def run_phase11_autonomous_correction(cfg: Phase11Config) -> str:
    """Phase 11 autonomous correction loop.

    Inputs:
      runs/<run_id>/stage7_research/STRATEGY_COMPARISON_TABLES.csv
      or explicit --source-csv (no implicit fallback).

    Outputs:
      runs/<run_id>/stage11/
        PHASE11_POLICY_CONFIG.json
        UNDERPERFORMANCE_DETECTION.json
        CORRECTION_ACTIONS.csv
        CORRECTED_STRATEGY_RANKING.csv
        RESEARCH_ROUTING_QUEUE.json
        CORRECTION_LOG.jsonl
        CORRECTION_MEMO.md
        DELEGATION_LEDGER.md
        CODE_AUDIT.md
    """

    run_root = os.path.join(cfg.runs_root, cfg.stage3_run_id)
    out_dir = os.path.join(run_root, "stage11")
    os.makedirs(out_dir, exist_ok=True)

    stage7_research_path = os.path.join(run_root, "stage7_research", "STRATEGY_COMPARISON_TABLES.csv")
    stage7_path = os.path.join(run_root, "stage7", "STRATEGY_COMPARISON_TABLES.csv")

    if cfg.source_csv:
        source_path = cfg.source_csv
    elif os.path.exists(stage7_research_path):
        source_path = stage7_research_path
    else:
        raise RuntimeError(
            "Phase 11 requires stage7_research strategy table or explicit source_csv. "
            "Fallback to stage7 is disabled by Phase15 governance."
        )

    source_df_raw = pd.read_csv(source_path)
    if source_df_raw.empty:
        raise RuntimeError("Phase 11 source strategy table is empty")

    source_df = _normalize_strategy_table(source_df_raw)
    assessments = [_assess_strategy(dict(r), cfg) for _, r in source_df.iterrows()]

    non_nan_rows = int(source_df[["n_trades", "pnl_sum", "pnl_mean", "hit_rate"]].notna().all(axis=1).sum())
    positive_trade_strategies = int((pd.to_numeric(source_df["n_trades"], errors="coerce").fillna(0) > 0).sum())
    total_trades = int(pd.to_numeric(source_df["n_trades"], errors="coerce").fillna(0).sum())

    information_bearing = bool(total_trades > 0 and positive_trade_strategies > 0 and non_nan_rows > 0)
    if not information_bearing:
        raise RuntimeError("Phase 11 refused: source metrics are not information-bearing")

    detection = {
        "created_at": _utc_now_iso(),
        "run_id": cfg.stage3_run_id,
        "source_path": source_path,
        "policy": asdict(cfg),
        "strategy_count": len(assessments),
        "evidence": {
            "total_trades": total_trades,
            "positive_trade_strategies": positive_trade_strategies,
            "fully_non_nan_rows": non_nan_rows,
            "input_information_bearing": information_bearing,
        },
        "underperforming_count": sum(1 for a in assessments if a.underperforming),
        "quarantine_count": sum(1 for a in assessments if a.action == "quarantine"),
        "demotion_count": sum(1 for a in assessments if a.action == "demote"),
        "records": [asdict(a) for a in assessments],
    }

    with open(os.path.join(out_dir, "PHASE11_POLICY_CONFIG.json"), "w", encoding="utf-8") as f:
        json.dump(asdict(cfg), f, indent=2)

    with open(os.path.join(out_dir, "UNDERPERFORMANCE_DETECTION.json"), "w", encoding="utf-8") as f:
        json.dump(detection, f, indent=2)

    actions_path = os.path.join(out_dir, "CORRECTION_ACTIONS.csv")
    with open(actions_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "strategy",
                "action",
                "severity",
                "underperforming",
                "health_score",
                "n_trades",
                "pnl_sum",
                "pnl_mean",
                "hit_rate",
                "reasons",
            ],
        )
        writer.writeheader()
        for a in assessments:
            writer.writerow(
                {
                    "strategy": a.strategy,
                    "action": a.action,
                    "severity": a.severity,
                    "underperforming": a.underperforming,
                    "health_score": a.health_score,
                    "n_trades": a.n_trades,
                    "pnl_sum": a.pnl_sum,
                    "pnl_mean": a.pnl_mean,
                    "hit_rate": a.hit_rate,
                    "reasons": "|".join(a.reasons),
                }
            )

    retained = [a for a in assessments if a.action == "retain"]
    demoted = [a for a in assessments if a.action == "demote"]

    ranked = sorted(retained, key=lambda a: (a.health_score, a.pnl_sum, a.hit_rate), reverse=True)
    ranked_demoted = sorted(demoted, key=lambda a: (a.health_score, a.pnl_sum, a.hit_rate), reverse=True)

    ranking_rows: List[Dict[str, Any]] = []
    rank = 1
    for a in ranked:
        ranking_rows.append({"rank": rank, "tier": "active", **asdict(a)})
        rank += 1
    for a in ranked_demoted:
        ranking_rows.append({"rank": rank, "tier": "watchlist", **asdict(a)})
        rank += 1

    pd.DataFrame(ranking_rows).to_csv(os.path.join(out_dir, "CORRECTED_STRATEGY_RANKING.csv"), index=False)

    routing = {
        "created_at": _utc_now_iso(),
        "run_id": cfg.stage3_run_id,
        "routes": [],
    }
    for a in assessments:
        if a.action in {"quarantine", "demote"}:
            routing["routes"].append(
                {
                    "strategy": a.strategy,
                    "route_to": "PRISM-research",
                    "priority": "P0" if a.action == "quarantine" else "P1",
                    "task": "perform root-cause analysis and propose correction candidate",
                    "reasons": a.reasons,
                    "required_artifacts": [
                        "ROOT_CAUSE_NOTE.md",
                        "CORRECTION_CANDIDATE_SPEC.md",
                        "REVALIDATION_PLAN.md",
                    ],
                }
            )

    with open(os.path.join(out_dir, "RESEARCH_ROUTING_QUEUE.json"), "w", encoding="utf-8") as f:
        json.dump(routing, f, indent=2)

    log_path = os.path.join(out_dir, "CORRECTION_LOG.jsonl")
    with open(log_path, "w", encoding="utf-8") as f:
        for a in assessments:
            entry = {
                "ts": _utc_now_iso(),
                "run_id": cfg.stage3_run_id,
                "strategy": a.strategy,
                "decision": a.action,
                "severity": a.severity,
                "reasons": a.reasons,
                "health_score": a.health_score,
            }
            f.write(json.dumps(entry) + "\n")

    with open(os.path.join(out_dir, "CORRECTION_MEMO.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 11 — Autonomous Correction Memo\n\n")
        f.write(f"- run_id: {cfg.stage3_run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n")
        f.write(f"- source_strategy_table: {source_path}\n\n")
        f.write("## Objective\n\n")
        f.write("Apply a governance-first autonomous correction loop: detect underperformance, quarantine/demote risky strategies, rerank active candidates, and route remediation work to research.\n\n")
        f.write("## Decisions\n\n")
        f.write(f"- total_strategies: {len(assessments)}\n")
        f.write(f"- quarantined: {sum(1 for a in assessments if a.action == 'quarantine')}\n")
        f.write(f"- demoted: {sum(1 for a in assessments if a.action == 'demote')}\n")
        f.write(f"- retained_active: {sum(1 for a in assessments if a.action == 'retain')}\n\n")
        f.write("## Claim-boundary safeguards\n\n")
        f.write("- This loop does **not** claim live tradable profitability.\n")
        f.write("- Outputs are routing and governance artifacts for research-only correction.\n")
        f.write("- Decisions are reversible and require revalidation before promotion.\n")

    with open(os.path.join(out_dir, "DELEGATION_LEDGER.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 11 Delegation Ledger\n\n")
        f.write(f"- run_id: {cfg.stage3_run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write("| strategy | action | delegated_to | priority | required_return_artifacts |\n")
        f.write("|---|---|---|---|---|\n")
        for r in routing["routes"]:
            f.write(
                f"| {r['strategy']} | {('quarantine' if r['priority']=='P0' else 'demote')} | {r['route_to']} | {r['priority']} | {', '.join(r['required_artifacts'])} |\n"
            )
        if not routing["routes"]:
            f.write("| (none) | retain | (none) | (none) | (none) |\n")

    with open(os.path.join(out_dir, "CODE_AUDIT.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 11 Code Audit\n\n")
        f.write(f"- run_id: {cfg.stage3_run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write("## Audit scope\n\n")
        f.write("- Input contracts: Stage 7 strategy comparison table only.\n")
        f.write("- Deterministic rule application: yes.\n")
        f.write("- Side effects: artifact writes under runs/<run_id>/stage11 only.\n\n")
        f.write("## Checks\n\n")
        f.write("- Underperformance detection criteria applied per strategy.\n")
        f.write("- Quarantine/demotion actions serialized to CSV and JSONL logs.\n")
        f.write("- Reranking excludes quarantined strategies from active tier.\n")
        f.write("- Research routing queue generated for all non-retained strategies.\n")

    return out_dir
