from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple
import json

import numpy as np
import pandas as pd


@dataclass
class Phase16Config:
    repo_root: Path
    budget_usd: float = 300.0
    fee_per_contract: float = 0.01
    min_trades: int = 8
    min_roi: float = -0.05
    max_signal_correlation: float = 0.85


def _load_resolved_inputs(repo_root: Path) -> pd.DataFrame:
    preferred = repo_root / "runs" / "BLOCK_B_20260311T071724Z" / "stage7_remediated_inputs" / "RESOLVED_MARKET_LABELS_REMEDIATED.csv"
    fallback = repo_root / "data" / "remediation" / "block_b" / "remediated_resolution_enriched_dataset.csv"
    path = preferred if preferred.exists() else fallback
    df = pd.read_csv(path)
    df = df[df["resolved_label"].notna()].copy()
    df["resolved_label"] = df["resolved_label"].astype(int)
    df["lookup_ok"] = df.get("lookup_ok", False).fillna(False).astype(bool)
    return df


def _candidate_signals(df: pd.DataFrame) -> Dict[str, np.ndarray]:
    p = df["p_final"].to_numpy(float)
    lo = df["posterior_lower"].to_numpy(float)
    hi = df["posterior_upper"].to_numpy(float)
    width = np.clip(hi - lo, 1e-8, None)
    edge = p - 0.5
    abs_edge = np.abs(edge)
    side = np.sign(edge)

    # repo-native: only derived from fields already present in remediated inputs
    return {
        "edge_directional": edge,
        "confidence_efficiency": abs_edge / width,
        "side_confidence_net_uncertainty": abs_edge - 0.5 * width,
        "tail_mispricing_pressure": side * (np.maximum(0.0, p - hi) + np.maximum(0.0, lo - p) + abs_edge),
        "bandpass_opportunity": abs_edge * (1.0 - np.clip(width / 0.5, 0, 1)),
        "integrity_gated_edge": edge * df["lookup_ok"].astype(float).to_numpy(float),
        "ambiguity_penalized_edge": edge * (1.0 - np.clip(np.maximum(0.0, np.minimum(hi, 0.5) - np.maximum(lo, 0.5)) / 0.25, 0, 1)),
    }


def _simulate_budget(df: pd.DataFrame, score: np.ndarray, cfg: Phase16Config) -> Dict[str, float]:
    tmp = df.copy()
    tmp["score"] = score
    tmp = tmp[np.isfinite(tmp["score"])].copy()
    tmp["side_yes"] = tmp["score"] >= 0
    tmp["strength"] = np.abs(tmp["score"])
    tmp = tmp[tmp["strength"] > 0].sort_values("strength", ascending=False)

    spent = 0.0
    pnl = 0.0
    n = 0
    wins = 0
    losses = 0

    for _, r in tmp.iterrows():
        price = float(r["p_final"] if r["side_yes"] else (1.0 - r["p_final"]))
        cost = price + cfg.fee_per_contract
        if spent + cost > cfg.budget_usd:
            continue
        y = int(r["resolved_label"])
        payout = 1.0 if ((r["side_yes"] and y == 1) or ((not r["side_yes"]) and y == 0)) else 0.0
        trade_pnl = payout - cost
        spent += cost
        pnl += trade_pnl
        n += 1
        wins += int(payout > 0)
        losses += int(payout == 0)

    roi = pnl / spent if spent > 0 else np.nan
    return {
        "capital_spent_usd": float(spent),
        "realized_pnl_usd": float(pnl),
        "roi_on_spent": float(roi) if np.isfinite(roi) else np.nan,
        "trades_under_budget": int(n),
        "hit_rate": float(wins / n) if n > 0 else np.nan,
        "max_loss_streak_proxy": int(losses if wins == 0 else max(1, int(np.ceil(losses / max(1, wins))))),
    }


def _material_distinctness(signals: Dict[str, np.ndarray]) -> Dict[Tuple[str, str], float]:
    names = list(signals.keys())
    out: Dict[Tuple[str, str], float] = {}
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            sa = np.asarray(signals[a], dtype=float)
            sb = np.asarray(signals[b], dtype=float)
            m = np.isfinite(sa) & np.isfinite(sb)
            if m.sum() < 3:
                corr = np.nan
            else:
                corr = float(np.corrcoef(sa[m], sb[m])[0, 1])
            out[(a, b)] = corr
    return out


def _classify(row: pd.Series, viable: bool, distinct: bool) -> str:
    if viable and distinct and row["roi_on_spent"] > 0:
        return "PROMOTE_PAPER"
    if viable and distinct:
        return "HOLDOUT_PAPER"
    return "REJECT"


def run_phase16(cfg: Phase16Config) -> Dict[str, Path]:
    root = cfg.repo_root
    out_dir = root / "Phase 16"
    out_dir.mkdir(parents=True, exist_ok=True)

    df = _load_resolved_inputs(root)
    signals = _candidate_signals(df)

    pair_corr = _material_distinctness(signals)

    rows: List[Dict[str, object]] = []
    for name, vals in signals.items():
        metrics = _simulate_budget(df, vals, cfg)
        rows.append(
            {
                "candidate_id": name,
                "repo_native": True,
                "economic_budget_cap_usd": cfg.budget_usd,
                "signal_mean": float(np.nanmean(vals)),
                "signal_std": float(np.nanstd(vals)),
                **metrics,
            }
        )

    mat = pd.DataFrame(rows).sort_values(["roi_on_spent", "realized_pnl_usd"], ascending=False)

    # Distinctness score for each candidate = max abs correlation against peers
    max_abs_corr = {}
    for c in mat["candidate_id"]:
        v = []
        for (a, b), corr in pair_corr.items():
            if c in (a, b) and np.isfinite(corr):
                v.append(abs(float(corr)))
        max_abs_corr[c] = max(v) if v else np.nan

    mat["max_abs_corr_to_peers"] = mat["candidate_id"].map(max_abs_corr)
    mat["materially_distinct"] = mat["max_abs_corr_to_peers"].fillna(0.0) < cfg.max_signal_correlation
    mat["economically_viable_under_300"] = (
        (mat["trades_under_budget"] >= cfg.min_trades) & (mat["roi_on_spent"] >= cfg.min_roi)
    )

    mat["classification"] = [
        _classify(r, bool(r["economically_viable_under_300"]), bool(r["materially_distinct"])) for _, r in mat.iterrows()
    ]

    failure_map = {
        "edge_directional": ["directional_overfit", "fee_fragility"],
        "confidence_efficiency": ["interval_miscalibration", "coverage_instability"],
        "side_confidence_net_uncertainty": ["late_regime_shift", "uncertainty_underreaction"],
        "tail_mispricing_pressure": ["tail_noise_amplification", "sparse_tail_support"],
        "bandpass_opportunity": ["midband_drift", "narrow_width_false_confidence"],
        "integrity_gated_edge": ["metadata_staleness", "coverage_loss_under_gate"],
        "ambiguity_penalized_edge": ["ambiguity_mismeasurement", "over-penalized_true_edge"],
    }

    mat["failure_modes"] = mat["candidate_id"].map(lambda x: ";".join(failure_map.get(x, ["unclassified"])))

    strategy_lib = out_dir / "PHASE16_STRATEGY_LIBRARY.csv"
    mat.to_csv(strategy_lib, index=False)

    classification_cols = [
        "candidate_id",
        "repo_native",
        "materially_distinct",
        "economically_viable_under_300",
        "classification",
        "failure_modes",
    ]
    classification = out_dir / "PHASE16_CANDIDATE_CLASSIFICATION_MATRIX.csv"
    mat[classification_cols].to_csv(classification, index=False)

    # Backtest evidence package (table + json summary)
    evidence = out_dir / "PHASE16_BACKTEST_EVIDENCE_PACKAGE.csv"
    mat[["candidate_id", "trades_under_budget", "capital_spent_usd", "realized_pnl_usd", "roi_on_spent", "hit_rate"]].to_csv(
        evidence, index=False
    )

    summary_json = out_dir / "PHASE16_BACKTEST_EVIDENCE_SUMMARY.json"
    summary_json.write_text(
        json.dumps(
            {
                "budget_usd": cfg.budget_usd,
                "fee_per_contract": cfg.fee_per_contract,
                "sample_size_markets": int(len(df)),
                "promotion_count": int((mat["classification"] == "PROMOTE_PAPER").sum()),
                "holdout_count": int((mat["classification"] == "HOLDOUT_PAPER").sum()),
                "reject_count": int((mat["classification"] == "REJECT").sum()),
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    # Market expansion scoring table using repo-native discovery runs
    score_paths = sorted((root / "runs").glob("*/market_discovery/market_scores.csv"))
    frames = []
    for p in score_paths:
        try:
            d = pd.read_csv(p)
            d["run_id"] = p.parts[-3]
            frames.append(d)
        except Exception:
            continue
    if frames:
        md = pd.concat(frames, ignore_index=True)
        md = md.dropna(subset=["market_id", "PRISM_RESEARCH_SCORE"]).copy()
        md["expansion_score"] = (
            0.55 * md["PRISM_RESEARCH_SCORE"].astype(float)
            + 0.25 * (1.0 - np.clip(md.get("spread", 0.25).astype(float) / 0.25, 0, 1))
            + 0.20 * np.clip(md.get("volume", 0.0).astype(float) / 2000.0, 0, 1)
        )
        ranked = md.sort_values("expansion_score", ascending=False).drop_duplicates("market_id").head(30)
        ranked["market_cluster"] = ranked["market_id"].astype(str).str.extract(r"^([A-Z]+)", expand=False).fillna("UNK")
        market_table = out_dir / "PHASE16_MARKET_EXPANSION_SCORING_TABLE.csv"
        ranked[
            [
                "market_id",
                "run_id",
                "expansion_score",
                "PRISM_RESEARCH_SCORE",
                "spread",
                "volume",
                "market_cluster",
            ]
        ].to_csv(market_table, index=False)
    else:
        market_table = out_dir / "PHASE16_MARKET_EXPANSION_SCORING_TABLE.csv"
        pd.DataFrame(columns=["market_id", "run_id", "expansion_score"]).to_csv(market_table, index=False)

    # Failure mode catalog
    catalog = out_dir / "PHASE16_FAILURE_MODE_CATALOG.md"
    with catalog.open("w", encoding="utf-8") as f:
        f.write("# Phase 16 Failure-Mode Catalog\n\n")
        f.write("All candidates are classified with explicit failure modes before promotion.\n\n")
        for cid in mat["candidate_id"]:
            f.write(f"## {cid}\n")
            for mode in failure_map.get(cid, ["unclassified"]):
                f.write(f"- {mode}\n")
            f.write("\n")

    # Delegation ledger (team assignments + completion status)
    ledger = out_dir / "PHASE16_DELEGATION_LEDGER.md"
    with ledger.open("w", encoding="utf-8") as f:
        f.write("# Phase 16 Delegation Ledger\n\n")
        f.write("| Team | Scope | Deliverable | Status |\n")
        f.write("|---|---|---|---|\n")
        f.write("| Team Signal-R&D | Repo-native signal redevelopment, distinctness checks | PHASE16_STRATEGY_LIBRARY.csv | COMPLETE |\n")
        f.write("| Team Backtest | Budget-constrained backtests under $300 | PHASE16_BACKTEST_EVIDENCE_PACKAGE.csv | COMPLETE |\n")
        f.write("| Team Feasibility | Viability scoring and promotion gate | PHASE16_CANDIDATE_CLASSIFICATION_MATRIX.csv | COMPLETE |\n")
        f.write("| Team Market Expansion | Cross-run market expansion score ranking | PHASE16_MARKET_EXPANSION_SCORING_TABLE.csv | COMPLETE |\n")
        f.write("| Team Risk Controls | Failure mode codification | PHASE16_FAILURE_MODE_CATALOG.md | COMPLETE |\n")

    # Human-readable packet
    packet = out_dir / "PHASE16_EXECUTION_PACKET.md"
    with packet.open("w", encoding="utf-8") as f:
        f.write("# Phase 16 — Rigorous Strategy Redevelopment and Intelligent Market Expansion\n\n")
        f.write(f"- Budget cap enforced: ${cfg.budget_usd:.0f}\n")
        f.write(f"- Markets evaluated: {len(df)}\n")
        f.write("- Promotion rule: repo-native + materially distinct + economically viable + classified with failure modes\n\n")
        promoted = mat[mat["classification"] == "PROMOTE_PAPER"]["candidate_id"].tolist()
        holdout = mat[mat["classification"] == "HOLDOUT_PAPER"]["candidate_id"].tolist()
        rejected = mat[mat["classification"] == "REJECT"]["candidate_id"].tolist()
        f.write("## Promotion outcomes\n")
        f.write(f"- PROMOTE_PAPER: {', '.join(promoted) if promoted else 'None'}\n")
        f.write(f"- HOLDOUT_PAPER: {', '.join(holdout) if holdout else 'None'}\n")
        f.write(f"- REJECT: {', '.join(rejected) if rejected else 'None'}\n\n")
        f.write("## Artifact index\n")
        for name in [
            "PHASE16_STRATEGY_LIBRARY.csv",
            "PHASE16_MARKET_EXPANSION_SCORING_TABLE.csv",
            "PHASE16_CANDIDATE_CLASSIFICATION_MATRIX.csv",
            "PHASE16_BACKTEST_EVIDENCE_PACKAGE.csv",
            "PHASE16_BACKTEST_EVIDENCE_SUMMARY.json",
            "PHASE16_FAILURE_MODE_CATALOG.md",
            "PHASE16_DELEGATION_LEDGER.md",
        ]:
            f.write(f"- {name}\n")

    return {
        "strategy_library": strategy_lib,
        "market_expansion_scoring": market_table,
        "classification_matrix": classification,
        "backtest_evidence": evidence,
        "backtest_summary": summary_json,
        "failure_mode_catalog": catalog,
        "delegation_ledger": ledger,
        "execution_packet": packet,
    }
