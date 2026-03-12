from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.stage15.strict_evaluation import Phase15Paths, enforce_no_fallback_inputs, leakage_audit, load_inputs, make_time_split, simulate_strict


def test_phase15_inputs_are_explicit_and_present() -> None:
    candidates, markets, policy, provenance = load_inputs(REPO_ROOT, Phase15Paths())
    issues = enforce_no_fallback_inputs(candidates, markets)
    assert provenance["candidate_csv"].endswith("REMEDIATION_BLOCK_C_CANDIDATE_SET_FOR_RERUN.csv")
    assert provenance["market_csv"].endswith("RESOLVED_MARKET_LABELS_REMEDIATED.csv")
    assert provenance["econ_csv"].endswith("REMEDIATION_BLOCK_B_POSITION_SIZING_AND_EXPOSURE.csv")
    assert issues == []
    assert policy.capital_base == 300.0


def test_time_split_is_strictly_monotone_and_disjoint() -> None:
    _, markets, policy, _ = load_inputs(REPO_ROOT, Phase15Paths())
    split_df, split = make_time_split(markets, policy)
    audit = leakage_audit(split_df, split)
    assert split.monotone is True
    assert split.train_rows > 0 and split.valid_rows > 0 and split.test_rows > 0
    assert audit["market_ids_disjoint"] is True
    assert audit["strict_temporal_order"] is True
    assert audit["passed"] is True


def test_strict_simulation_never_breaches_reserve_floor() -> None:
    candidates, markets, policy, _ = load_inputs(REPO_ROOT, Phase15Paths())
    split_df, _ = make_time_split(markets, policy)
    summary, trades = simulate_strict(candidates, split_df, policy)
    assert not summary.empty
    assert not trades.empty
    executed = trades[trades["status"] == "executed"]
    assert (executed["cash_after"] >= policy.reserve_floor - 1e-9).all()
    assert set(summary["time_segment"]) == {"train", "validation", "test"}
