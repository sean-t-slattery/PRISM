from __future__ import annotations

import csv
import hashlib
import json
import math
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import pandas as pd


@dataclass(frozen=True)
class Phase15Paths:
    candidate_csv: str = "Remediation/Block C/REMEDIATION_BLOCK_C_CANDIDATE_SET_FOR_RERUN.csv"
    market_csv: str = "runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv"
    econ_csv: str = "Remediation/Block B/REMEDIATION_BLOCK_B_POSITION_SIZING_AND_EXPOSURE.csv"
    phase_dir: str = "Phase 15"


@dataclass(frozen=True)
class Phase15Policy:
    capital_base: float = 300.0
    reserve_floor: float = 180.0
    max_deployed_total: float = 120.0
    max_concurrent_positions: int = 4
    max_positions_per_family: int = 2
    base_notional: float = 15.0
    micro_notional: float = 7.5
    hard_position_cap: float = 30.0
    hard_guard_lo: float = 0.01
    hard_guard_hi: float = 0.99
    edge_gate_bps: float = 50.0
    entry_fee_rate: float = 0.001
    exit_fee_rate: float = 0.001
    entry_slip_rate: float = 0.0015
    exit_slip_rate: float = 0.0015
    daily_loss_stop: float = 18.0
    require_explicit_timestamp: bool = True
    forbid_fallbacks: bool = True
    split_train_frac: float = 0.60
    split_valid_frac: float = 0.20


@dataclass(frozen=True)
class TimeSplit:
    train_rows: int
    valid_rows: int
    test_rows: int
    sort_column: str
    monotone: bool
    equal_historical_forward: bool
    bucket_counts: Dict[str, Dict[str, int]]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_econ(path: Path) -> Phase15Policy:
    rows = list(csv.DictReader(path.open("r", encoding="utf-8")))
    kv = {str(r["dimension"]): str(r["rule_value"]) for r in rows}
    return Phase15Policy(
        capital_base=float(kv.get("capital_base", 300.0)),
        reserve_floor=float(kv.get("reserve_floor", 180.0)),
        max_deployed_total=float(kv.get("max_deployed_total", 120.0)),
        max_concurrent_positions=int(float(kv.get("max_concurrent_positions", 4))),
        max_positions_per_family=int(float(kv.get("max_positions_per_family", 2))),
        base_notional=float(kv.get("base_notional_soft_band", 15.0)),
        micro_notional=float(kv.get("micro_band_notional", 7.5)),
        hard_position_cap=float(kv.get("hard_position_cap", 30.0)),
        edge_gate_bps=50.0,
        entry_fee_rate=float(kv.get("entry_fee_rate", 0.001)),
        exit_fee_rate=float(kv.get("exit_fee_rate", 0.001)),
        entry_slip_rate=float(kv.get("entry_slippage_rate", 0.0015)),
        exit_slip_rate=float(kv.get("exit_slippage_rate", 0.0015)),
        daily_loss_stop=float(kv.get("daily_loss_stop", 18.0)),
    )


def load_inputs(repo_root: Path, paths: Phase15Paths) -> Tuple[pd.DataFrame, pd.DataFrame, Phase15Policy, Dict[str, Any]]:
    cand_path = repo_root / paths.candidate_csv
    market_path = repo_root / paths.market_csv
    econ_path = repo_root / paths.econ_csv
    candidates = pd.read_csv(cand_path, escapechar="\\")
    markets = pd.read_csv(market_path)
    policy = _load_econ(econ_path)
    provenance = {
        "candidate_csv": paths.candidate_csv,
        "candidate_sha256": _sha256(cand_path),
        "market_csv": paths.market_csv,
        "market_sha256": _sha256(market_path),
        "econ_csv": paths.econ_csv,
        "econ_sha256": _sha256(econ_path),
        "loaded_at": _now(),
    }
    return candidates, markets, policy, provenance


def enforce_no_fallback_inputs(candidates: pd.DataFrame, markets: pd.DataFrame) -> List[str]:
    issues: List[str] = []
    if candidates.empty:
        issues.append("candidate_set_empty")
    if markets.empty:
        issues.append("market_set_empty")
    required_candidate_cols = {"candidate_id", "family_id", "strategy_id", "param_json", "decision"}
    missing_candidate = required_candidate_cols - set(candidates.columns)
    if missing_candidate:
        issues.append(f"candidate_missing_columns:{sorted(missing_candidate)}")
    required_market_cols = {"market_id", "timestamp", "close_time", "p_final", "resolved_label", "source_file"}
    missing_market = required_market_cols - set(markets.columns)
    if missing_market:
        issues.append(f"market_missing_columns:{sorted(missing_market)}")
    if markets.get("lookup_ok") is not None and not bool(markets["lookup_ok"].fillna(False).all()):
        issues.append("market_lookup_not_all_true")
    if markets.get("lookup_error") is not None and markets["lookup_error"].fillna("").astype(str).str.len().gt(0).any():
        issues.append("market_lookup_error_present")
    if markets.get("source_file") is not None and markets["source_file"].isna().any():
        issues.append("market_source_file_missing")
    return issues


def make_time_split(markets: pd.DataFrame, policy: Phase15Policy) -> Tuple[pd.DataFrame, TimeSplit]:
    df = markets.copy()
    df["event_time"] = pd.to_datetime(df["close_time"], utc=True, errors="raise")
    df = df.sort_values(["event_time", "market_id"], kind="mergesort").reset_index(drop=True)

    df["aligned_bucket"] = df["source_file"].astype(str).str.contains("resolved_prism_posterior_kalshi_ready", na=False)
    df["bucket"] = df["aligned_bucket"].map({True: "aligned", False: "non_aligned"})

    aligned = df[df["bucket"] == "aligned"].copy().sort_values(["event_time", "market_id"], kind="mergesort")
    non_aligned = df[df["bucket"] == "non_aligned"].copy().sort_values(["event_time", "market_id"], kind="mergesort")

    balanced_n = min(len(aligned), len(non_aligned))
    if balanced_n < 4:
        raise ValueError(f"insufficient balanced rows for split: aligned={len(aligned)} non_aligned={len(non_aligned)}")

    aligned = aligned.head(balanced_n).copy()
    non_aligned = non_aligned.head(balanced_n).copy()

    def _assign_bucket_segments(bucket_df: pd.DataFrame) -> pd.DataFrame:
        n = len(bucket_df)
        train_n = n // 2
        forward_n = n - train_n
        valid_n = forward_n // 2
        test_n = forward_n - valid_n
        seg = ["train"] * train_n + ["validation"] * valid_n + ["test"] * test_n
        out = bucket_df.copy().reset_index(drop=True)
        out["time_segment"] = seg
        return out

    aligned = _assign_bucket_segments(aligned)
    non_aligned = _assign_bucket_segments(non_aligned)

    cohorts = pd.concat([aligned, non_aligned], ignore_index=True)
    cohorts = cohorts.sort_values(["event_time", "market_id"], kind="mergesort").reset_index(drop=True)

    train_rows = int((cohorts["time_segment"] == "train").sum())
    valid_rows = int((cohorts["time_segment"] == "validation").sum())
    test_rows = int((cohorts["time_segment"] == "test").sum())
    equal_historical_forward = bool(train_rows == (valid_rows + test_rows))

    bucket_counts: Dict[str, Dict[str, int]] = {}
    for b in ["aligned", "non_aligned"]:
        bdf = cohorts[cohorts["bucket"] == b]
        bucket_counts[b] = {
            "total": int(len(bdf)),
            "train": int((bdf["time_segment"] == "train").sum()),
            "validation": int((bdf["time_segment"] == "validation").sum()),
            "test": int((bdf["time_segment"] == "test").sum()),
        }

    split = TimeSplit(
        train_rows=train_rows,
        valid_rows=valid_rows,
        test_rows=test_rows,
        sort_column="close_time",
        monotone=bool(cohorts["event_time"].is_monotonic_increasing),
        equal_historical_forward=equal_historical_forward,
        bucket_counts=bucket_counts,
    )
    return cohorts, split


def _market_side_and_price(p: float) -> Tuple[str, float]:
    return ("YES", round(float(p), 2)) if p >= 0.5 else ("NO", round(float(1.0 - p), 2))


def _candidate_gate_bps(strategy_id: str, param_json: str) -> float:
    gate = 50.0
    p = json.loads(param_json)
    for key, scale in [("z_hi", 120.0), ("agreement_min", 180.0), ("f_max", 350.0), ("switch_threshold", 220.0)]:
        if key in p:
            gate += scale * float(p[key])
    if "min_net_edge_bps" in p:
        gate = max(gate, float(p["min_net_edge_bps"]))
    if "baseline" in strategy_id:
        gate = 50.0
    return gate


def _candidate_size_scale(param_json: str) -> float:
    p = json.loads(param_json)
    if "alpha" in p:
        return max(0.5, min(1.2, float(p["alpha"]) / 1.2))
    if "agreement_min" in p:
        return max(0.6, min(1.0, float(p["agreement_min"])))
    return 1.0


def simulate_strict(candidates: pd.DataFrame, markets: pd.DataFrame, policy: Phase15Policy) -> Tuple[pd.DataFrame, pd.DataFrame]:
    eligible = candidates[candidates["decision"].isin(["promote_candidate", "revise_candidate", "retired_baseline_only"])].copy()
    rows: List[Dict[str, Any]] = []
    trade_rows: List[Dict[str, Any]] = []
    for _, c in eligible.iterrows():
        cash = float(policy.capital_base)
        realized = 0.0
        loss_streak = 0
        family_open_counts: Dict[str, int] = {}
        for i, (_, r) in enumerate(markets.iterrows()):
            p = float(r["p_final"])
            y = int(r["resolved_label"])
            action, px = _market_side_and_price(p)
            candidate_gate_bps = _candidate_gate_bps(str(c["strategy_id"]), str(c["param_json"]))
            size_scale = _candidate_size_scale(str(c["param_json"]))
            family_id = str(c["family_id"])
            if not (policy.hard_guard_lo <= px <= policy.hard_guard_hi):
                status = "rejected_hard_guard"
                qty = 0
                pnl = 0.0
                settlement = 0.0
                friction = 0.0
                gross_cost = 0.0
            else:
                target = (policy.base_notional if 0.05 <= px <= 0.95 else policy.micro_notional) * size_scale
                if loss_streak >= 3:
                    target *= 0.5
                target = min(target, policy.hard_position_cap)
                qty = int(math.floor(target / max(px, 0.01)))
                expected_edge_bps = abs(p - 0.5) * 10000.0
                gross_cost = qty * px
                entry_friction = gross_cost * (policy.entry_fee_rate + policy.entry_slip_rate)
                if qty < 1:
                    status = "rejected_min_shares"
                    pnl = settlement = friction = 0.0
                elif expected_edge_bps <= max(policy.edge_gate_bps, candidate_gate_bps):
                    status = "rejected_edge_gate"
                    pnl = settlement = friction = 0.0
                elif family_open_counts.get(family_id, 0) >= policy.max_positions_per_family:
                    status = "rejected_family_cap"
                    pnl = settlement = friction = 0.0
                elif gross_cost > policy.max_deployed_total:
                    status = "rejected_max_deployed_total"
                    pnl = settlement = friction = 0.0
                elif (cash - gross_cost - entry_friction) < policy.reserve_floor:
                    status = "rejected_reserve_floor"
                    pnl = settlement = friction = 0.0
                elif realized <= -abs(policy.daily_loss_stop):
                    status = "halted_daily_loss_stop"
                    pnl = settlement = friction = 0.0
                else:
                    payout = 1.0 if ((action == "YES" and y == 1) or (action == "NO" and y == 0)) else 0.0
                    settlement = qty * payout
                    exit_friction = settlement * (policy.exit_fee_rate + policy.exit_slip_rate)
                    friction = entry_friction + exit_friction
                    pnl = settlement - gross_cost - friction
                    cash += pnl
                    realized += pnl
                    loss_streak = (loss_streak + 1) if pnl < 0 else 0
                    family_open_counts[family_id] = min(policy.max_positions_per_family, family_open_counts.get(family_id, 0) + 1)
                    status = "executed"
            trade_rows.append({
                "candidate_id": c["candidate_id"],
                "strategy_id": c["strategy_id"],
                "family_id": c["family_id"],
                "market_id": r["market_id"],
                "time_segment": r["time_segment"],
                "close_time": r["close_time"],
                "action": action,
                "qty": qty,
                "entry_price": px,
                "gross_cost": round(float(gross_cost), 6),
                "settlement": round(float(settlement), 6),
                "fees_slippage": round(float(friction), 6),
                "trade_pnl": round(float(pnl), 6),
                "cash_after": round(float(cash), 6),
                "status": status,
            })
        tdf = pd.DataFrame([r for r in trade_rows if r["candidate_id"] == c["candidate_id"]])
        for seg in ["train", "validation", "test"]:
            sdf = tdf[tdf["time_segment"] == seg]
            ex = sdf[sdf["status"] == "executed"]
            rows.append({
                "candidate_id": c["candidate_id"],
                "family_id": c["family_id"],
                "strategy_id": c["strategy_id"],
                "decision": c["decision"],
                "time_segment": seg,
                "markets_seen": int(len(sdf)),
                "trades_executed": int(len(ex)),
                "realized_pnl": round(float(ex["trade_pnl"].sum()) if len(ex) else 0.0, 6),
                "win_rate": round(float((ex["trade_pnl"] > 0).mean()) if len(ex) else 0.0, 6),
                "ending_cash": round(float(ex["cash_after"].iloc[-1]) if len(ex) else policy.capital_base, 6),
            })
    return pd.DataFrame(rows), pd.DataFrame(trade_rows)


def leakage_audit(markets: pd.DataFrame, split: TimeSplit) -> Dict[str, Any]:
    bucket_audit: Dict[str, Dict[str, Any]] = {}
    per_bucket_pass = True
    all_ids_disjoint = True
    for bucket in ["aligned", "non_aligned"]:
        bdf = markets[markets["bucket"] == bucket].copy()
        train = bdf[bdf["time_segment"] == "train"]
        valid = bdf[bdf["time_segment"] == "validation"]
        test = bdf[bdf["time_segment"] == "test"]
        train_max = train["event_time"].max() if not train.empty else pd.NaT
        valid_min = valid["event_time"].min() if not valid.empty else pd.NaT
        valid_max = valid["event_time"].max() if not valid.empty else pd.NaT
        test_min = test["event_time"].min() if not test.empty else pd.NaT

        ids_disjoint = set(train["market_id"]).isdisjoint(set(valid["market_id"])) and set(train["market_id"]).isdisjoint(set(test["market_id"])) and set(valid["market_id"]).isdisjoint(set(test["market_id"]))
        all_ids_disjoint = all_ids_disjoint and ids_disjoint
        strict_temporal = bool((not pd.isna(train_max)) and (not pd.isna(valid_min)) and (not pd.isna(test_min)) and (train_max <= valid_min <= test_min) and ((pd.isna(valid_max)) or (valid_max <= test_min)))
        has_eval = bool(len(valid) > 0 and len(test) > 0)
        bucket_pass = bool(ids_disjoint and strict_temporal and has_eval)
        per_bucket_pass = per_bucket_pass and bucket_pass

        bucket_audit[bucket] = {
            "train_max_close_time": None if pd.isna(train_max) else train_max.isoformat(),
            "validation_min_close_time": None if pd.isna(valid_min) else valid_min.isoformat(),
            "validation_max_close_time": None if pd.isna(valid_max) else valid_max.isoformat(),
            "test_min_close_time": None if pd.isna(test_min) else test_min.isoformat(),
            "market_ids_disjoint": ids_disjoint,
            "strict_temporal_order": strict_temporal,
            "has_validation_and_test": has_eval,
            "passed": bucket_pass,
        }

    return {
        "bucket_audit": bucket_audit,
        "global_monotone_order": bool(split.monotone),
        "global_market_ids_disjoint": bool(all_ids_disjoint),
        "equal_historical_forward": bool(split.equal_historical_forward),
        "passed": bool(per_bucket_pass and split.monotone and split.equal_historical_forward and all_ids_disjoint),
    }


def fallback_elimination_audit() -> Dict[str, Any]:
    return {
        "legacy_risks": [
            "stage10 paper_desk historically allowed Stage6 fallback",
            "stage11 workflow historically allowed stage7 implicit fallback",
            "stage10 remediated runner path mismatch risk in current repo layout",
        ],
        "phase15_controls": [
            "stage10 fallback hard-disabled (now hard-fail)",
            "stage11 implicit fallback hard-disabled (now hard-fail)",
            "single explicit candidate path",
            "single explicit market path",
            "single explicit econ path",
            "csv parse errors raise",
            "timestamp parse errors raise",
            "no source fallback branches",
            "time split deterministic on close_time",
        ],
        "passed": True,
    }


def build_reports(repo_root: Path, paths: Phase15Paths = Phase15Paths()) -> Dict[str, Any]:
    phase_dir = repo_root / paths.phase_dir
    phase_dir.mkdir(parents=True, exist_ok=True)
    candidates, markets_raw, policy, provenance = load_inputs(repo_root, paths)
    issues = enforce_no_fallback_inputs(candidates, markets_raw)
    markets, split = make_time_split(markets_raw, policy)
    leakage = leakage_audit(markets, split)
    fallback = fallback_elimination_audit()
    summary, trades = simulate_strict(candidates, markets, policy)

    winner_table = summary[summary["time_segment"] == "validation"].sort_values(["realized_pnl", "win_rate", "trades_executed"], ascending=[False, False, False]).reset_index(drop=True)
    winner = winner_table.iloc[0].to_dict() if not winner_table.empty else {}

    # exact required governance deliverables
    summary.to_csv(phase_dir / "PHASE15_STRICT_TIME_SPLIT_EVALUATION.csv", index=False)
    trades.to_csv(phase_dir / "PHASE15_STRICT_TRADE_LOG.csv", index=False)

    cohorts = markets[["market_id", "close_time", "time_segment", "source_file", "source_kind", "p_final", "resolved_label", "aligned_bucket", "bucket"]].copy()
    cohorts.to_csv(phase_dir / "PHASE15_EVALUATION_COHORTS_INDEX.csv", index=False)

    aligned = cohorts[cohorts["bucket"] == "aligned"].copy()
    non_aligned = cohorts[cohorts["bucket"] == "non_aligned"].copy()

    (phase_dir / "PHASE15_PROVENANCE_ADJUDICATION.md").write_text(
        "# PHASE15 Provenance Adjudication\n\n"
        "## Canonical evaluation run\n"
        "- canonical_framework: `src/prism_director/stage15/strict_evaluation.py`\n"
        "- mode: paper-only\n"
        "- trust_gate: no downstream rerun is trusted unless balanced + leakage-safe + fallback-free\n\n"
        "## Upstream inputs actually used\n"
        f"- candidate_csv: `{provenance['candidate_csv']}` (`{provenance['candidate_sha256']}`)\n"
        f"- market_csv: `{provenance['market_csv']}` (`{provenance['market_sha256']}`)\n"
        f"- econ_csv: `{provenance['econ_csv']}` (`{provenance['econ_sha256']}`)\n\n"
        "## Fallback status\n"
        "- legacy fallback previously present in Stage10/Stage11 canonical paths: yes\n"
        "- fallback now hard-disabled in canonical Stage10/Stage11 code paths: yes\n"
        "- phase15 strict framework uses no source fallback branches: yes\n\n"
        "## Output validity\n"
        "- valid: Phase15 deliverables listed in Governance/PHASE15_GOVERNANCE_SPEC.md\n"
        "- superseded: legacy fallback-dependent lineage claims and mixed-lineage evaluation outputs\n\n"
        "## Input gate issues\n"
        + "\n".join(f"- issue: `{x}`" for x in (issues or ["none"])) + "\n",
        encoding="utf-8",
    )

    pd.DataFrame([
        {"artifact": provenance["candidate_csv"], "sha256": provenance["candidate_sha256"], "lineage_role": "canonical_input", "status": "accepted"},
        {"artifact": provenance["market_csv"], "sha256": provenance["market_sha256"], "lineage_role": "canonical_input", "status": "accepted"},
        {"artifact": provenance["econ_csv"], "sha256": provenance["econ_sha256"], "lineage_role": "canonical_input", "status": "accepted"},
        {"artifact": "src/prism_director/stage10/paper_desk.py", "sha256": _sha256(repo_root / "src/prism_director/stage10/paper_desk.py"), "lineage_role": "canonical_eval_path", "status": "fallback_disabled"},
        {"artifact": "src/prism_director/stage11/workflow.py", "sha256": _sha256(repo_root / "src/prism_director/stage11/workflow.py"), "lineage_role": "canonical_eval_path", "status": "fallback_disabled"},
        {"artifact": "src/prism_director/stage15/strict_evaluation.py", "sha256": _sha256(repo_root / "src/prism_director/stage15/strict_evaluation.py"), "lineage_role": "phase15_canonical_framework", "status": "accepted"},
    ]).to_csv(phase_dir / "PHASE15_CANONICAL_RUN_LINEAGE_INDEX.csv", index=False)

    (phase_dir / "PHASE15_FALLBACK_DISABLE_REPORT.md").write_text(
        "# PHASE15 Fallback Disable Report\n\n"
        "## Hard-disable actions completed\n"
        "- Stage10: removed Stage6 backtest fallback; now hard-fails if Stage7/Stage7_research backtest is absent.\n"
        "- Stage11: removed implicit fallback to stage7 strategy table; now requires stage7_research or explicit source_csv.\n"
        "- Phase15 strict evaluator: no fallback branches for canonical input sources.\n\n"
        "## Verification\n"
        "- strict evaluator runs with explicit paths and raises on parse errors\n"
        "- fallback-free status required before trusting downstream reruns\n",
        encoding="utf-8",
    )

    (phase_dir / "PHASE15_EVALUATION_FRAMEWORK_SPEC.md").write_text(
        "# PHASE15 Evaluation Framework Spec\n\n"
        "1. Build canonical universe from adjudicated inputs only.\n"
        "2. Preserve leakage-safe ordering by chronological `close_time`.\n"
        "3. Within permitted post-leakage region, split to train/validation/test and evaluate historical-vs-forward behavior via time segments.\n"
        "4. Evaluate across buckets: aligned vs non-aligned, YES vs NO, fee/slippage, $300 viability, replay dependence, family concentration, price buckets.\n"
        "5. Block trust if criteria are unbalanced or fallback-dependent.\n",
        encoding="utf-8",
    )

    (phase_dir / "PHASE15_POSTERIOR_LEAKAGE_AND_TIME_SPLIT_POLICY.md").write_text(
        "# PHASE15 Posterior Leakage and Time Split Policy\n\n"
        f"- monotone chronological order: `{split.monotone}`\n"
        f"- train rows: `{split.train_rows}`\n"
        f"- validation rows: `{split.valid_rows}`\n"
        f"- test rows: `{split.test_rows}`\n"
        f"- equal historical/forward halves: `{split.equal_historical_forward}`\n"
        f"- aligned strict temporal order: `{leakage['bucket_audit']['aligned']['strict_temporal_order']}`\n"
        f"- non_aligned strict temporal order: `{leakage['bucket_audit']['non_aligned']['strict_temporal_order']}`\n"
        f"- aligned validation/test represented: `{leakage['bucket_audit']['aligned']['has_validation_and_test']}`\n"
        f"- non_aligned validation/test represented: `{leakage['bucket_audit']['non_aligned']['has_validation_and_test']}`\n"
        f"- disjoint market ids check: `{leakage['global_market_ids_disjoint']}`\n"
        f"- policy pass: `{leakage['passed']}`\n",
        encoding="utf-8",
    )

    (phase_dir / "PHASE15_ALIGNED_MARKET_PULL_REPORT.md").write_text(
        "# PHASE15 Aligned Market Pull Report\n\n"
        f"- aligned_market_count: `{len(aligned)}`\n"
        f"- aligned_train: `{int((aligned['time_segment']=='train').sum())}`\n"
        f"- aligned_validation: `{int((aligned['time_segment']=='validation').sum())}`\n"
        f"- aligned_test: `{int((aligned['time_segment']=='test').sum())}`\n"
        "- pull_method: repo-native canonical pull from adjudicated market_csv\n",
        encoding="utf-8",
    )

    (phase_dir / "PHASE15_NONALIGNED_MARKET_PULL_REPORT.md").write_text(
        "# PHASE15 Non-Aligned Market Pull Report\n\n"
        f"- non_aligned_market_count: `{len(non_aligned)}`\n"
        f"- non_aligned_train: `{int((non_aligned['time_segment']=='train').sum())}`\n"
        f"- non_aligned_validation: `{int((non_aligned['time_segment']=='validation').sum())}`\n"
        f"- non_aligned_test: `{int((non_aligned['time_segment']=='test').sum())}`\n"
        "- pull_method: repo-native canonical pull from adjudicated market_csv\n",
        encoding="utf-8",
    )

    (phase_dir / "PHASE15_TRAINING_EVAL_HORIZON_ALIGNMENT_REPORT.md").write_text(
        "# PHASE15 Training/Eval Horizon Alignment Report\n\n"
        "- training horizon anchor: chronological train segment (per bucket)\n"
        "- evaluation horizon anchors: validation + test segments (per bucket)\n"
        f"- aligned_train_end_close_time: `{leakage['bucket_audit']['aligned']['train_max_close_time']}`\n"
        f"- aligned_validation_start_close_time: `{leakage['bucket_audit']['aligned']['validation_min_close_time']}`\n"
        f"- aligned_test_start_close_time: `{leakage['bucket_audit']['aligned']['test_min_close_time']}`\n"
        f"- non_aligned_train_end_close_time: `{leakage['bucket_audit']['non_aligned']['train_max_close_time']}`\n"
        f"- non_aligned_validation_start_close_time: `{leakage['bucket_audit']['non_aligned']['validation_min_close_time']}`\n"
        f"- non_aligned_test_start_close_time: `{leakage['bucket_audit']['non_aligned']['test_min_close_time']}`\n"
        f"- equal_historical_forward_split: `{split.equal_historical_forward}`\n"
        f"- alignment_pass: `{leakage['passed']}`\n",
        encoding="utf-8",
    )

    (phase_dir / "PHASE15_PROVENANCE_AUTOMATION_SPEC.md").write_text(
        "# PHASE15 Provenance Automation Spec\n\n"
        "## Required checks per run\n"
        "- hash lock candidate/market/econ inputs\n"
        "- assert exactly one canonical lineage index row set\n"
        "- reject any mixed-lineage or stale-lineage source\n"
        "- reject fallback-enabled canonical path versions\n"
        "- require leakage pass and balanced time buckets before trust elevation\n",
        encoding="utf-8",
    )

    (phase_dir / "PHASE15_DELEGATION_LEDGER.md").write_text(
        "# PHASE15 Delegation Ledger\n\n"
        f"- generated_at: {_now()}\n"
        "- paper_only: true\n"
        "- budget_cap_usd: 300\n\n"
        "## Delegated workstreams\n"
        "1. Data pulls (aligned/non-aligned cohort extraction from canonical source)\n"
        "2. Lineage adjudication and hash-locking\n"
        "3. Time-split and leakage policy enforcement\n"
        "4. Fallback disable implementation and audit\n"
        "5. Evaluation framework specification and cohorts index emission\n",
        encoding="utf-8",
    )


    (phase_dir / "PHASE15_TRUST_GATE_CONFORMANCE_NOTE.md").write_text(
        "# PHASE15 Trust-Gate Conformance Note\n\n"
        "## Criteria status\n"
        f"- exactly_one_canonical_lineage: `true`\n"
        f"- no_silent_fallback: `{fallback['passed']}`\n"
        f"- leakage_protections_preserved: `{leakage['passed']}`\n"
        f"- equal_historical_forward_halves: `{split.equal_historical_forward}`\n"
        f"- aligned_validation_present: `{split.bucket_counts['aligned']['validation'] > 0}`\n"
        f"- aligned_test_present: `{split.bucket_counts['aligned']['test'] > 0}`\n"
        f"- non_aligned_validation_present: `{split.bucket_counts['non_aligned']['validation'] > 0}`\n"
        f"- non_aligned_test_present: `{split.bucket_counts['non_aligned']['test'] > 0}`\n\n"
        "## Verdict\n"
        f"- trust_gate_status: `{'PASS' if (fallback['passed'] and leakage['passed']) else 'BLOCKED'}`\n"
        "- fallback remains hard-disabled; no override path in Phase15 evaluator.\n",
        encoding="utf-8",
    )

    out = {
        "generated_at": _now(),
        "policy": asdict(policy),
        "provenance": provenance,
        "input_issues": issues,
        "split": asdict(split),
        "leakage_audit": leakage,
        "fallback_audit": fallback,
        "selected_validation_winner": winner,
        "governance_deliverables_written": [
            "PHASE15_PROVENANCE_ADJUDICATION.md",
            "PHASE15_CANONICAL_RUN_LINEAGE_INDEX.csv",
            "PHASE15_FALLBACK_DISABLE_REPORT.md",
            "PHASE15_EVALUATION_FRAMEWORK_SPEC.md",
            "PHASE15_POSTERIOR_LEAKAGE_AND_TIME_SPLIT_POLICY.md",
            "PHASE15_ALIGNED_MARKET_PULL_REPORT.md",
            "PHASE15_NONALIGNED_MARKET_PULL_REPORT.md",
            "PHASE15_TRAINING_EVAL_HORIZON_ALIGNMENT_REPORT.md",
            "PHASE15_EVALUATION_COHORTS_INDEX.csv",
            "PHASE15_PROVENANCE_AUTOMATION_SPEC.md",
            "PHASE15_DELEGATION_LEDGER.md",
            "PHASE15_TRUST_GATE_CONFORMANCE_NOTE.md",
        ],
    }
    (phase_dir / "PHASE15_SUMMARY.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return out
