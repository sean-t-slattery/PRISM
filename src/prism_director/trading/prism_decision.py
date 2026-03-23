from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional

import hashlib
import math

from src.capopm.corrections.stage1_behavioral import apply_behavioral_weights
from src.capopm.corrections.stage2_structural import apply_linear_offsets
from src.capopm.hybrid_prior import build_ml_beta, build_structural_beta, fuse_priors
from src.capopm.likelihood import beta_binomial_update


@dataclass
class _TapeTrade:
    side: str
    size: float
    implied_yes_before: float = 0.5


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _as_prob(x: Any) -> Optional[float]:
    try:
        v = float(str(x))
    except Exception:
        return None
    if v > 1.0 and v <= 100.0:
        v = v / 100.0
    if v < 0.0 or v > 1.0:
        return None
    return v


def _to_float(x: Any, default: float = 0.0) -> float:
    try:
        return float(str(x))
    except Exception:
        return default


def _compute_q_str_surrogate(scfg: Mapping[str, Any]) -> float:
    """Lightweight deterministic surrogate equivalent to structural prior shape."""
    s0 = float(scfg.get("S0", 1.0))
    k = float(scfg.get("K", 1.0))
    t = float(scfg.get("T", 1.0))
    v0 = max(float(scfg.get("V0", 0.04)), 1e-12)
    kappa = float(scfg.get("kappa", 1.0))
    theta = float(scfg.get("theta", 0.04))
    xi = float(scfg.get("xi", 0.2))
    rho = float(scfg.get("rho", -0.3))
    alpha = float(scfg.get("alpha", 0.7))
    lam = float(scfg.get("lambda", 0.1))

    if s0 <= 0.0 or k <= 0.0 or t <= 0.0:
        raise ValueError("invalid structural inputs")

    moneyness = math.log(s0 / k)
    vol_scale = math.sqrt(v0)
    score = (
        moneyness / max(vol_scale * math.sqrt(t), 1e-12)
        + 0.1 * (alpha - 0.5)
        + 0.05 * (kappa - 1.0)
        + 0.05 * (theta - v0)
        + 0.05 * rho
        - 0.05 * lam
        + 0.02 * xi
    )
    q = 1.0 / (1.0 + math.exp(-score))
    return min(max(q, 1e-12), 1.0 - 1e-12)


def _compute_r_ml(ml_cfg: Mapping[str, Any]) -> float:
    r = float(ml_cfg.get("r_ml", 1.0))
    return min(max(r, 0.0), 1.0)


def _compute_n_ml(r_ml: float, n_ml_eff: float, n_ml_scale: float) -> float:
    return max(0.0, r_ml * max(0.0, n_ml_eff) * max(0.0, n_ml_scale))


def _extract_trades(raw_trades: Iterable[Mapping[str, Any]]) -> List[_TapeTrade]:
    out: List[_TapeTrade] = []
    for t in raw_trades:
        if not isinstance(t, Mapping):
            continue
        side_raw = (t.get("side") or t.get("taker_side") or t.get("direction") or "").strip().lower()
        if side_raw in {"yes", "buy_yes", "long_yes"}:
            side = "YES"
        elif side_raw in {"no", "buy_no", "long_no"}:
            side = "NO"
        else:
            continue
        size = _to_float(t.get("count", t.get("size", t.get("quantity", 0.0))), 0.0)
        if size <= 0.0:
            continue
        p_mkt = _as_prob(t.get("price", t.get("yes_price", 0.5)))
        if p_mkt is None:
            p_mkt = 0.5
        out.append(_TapeTrade(side=side, size=size, implied_yes_before=float(p_mkt)))
    return out


def build_prism_decision(
    *,
    run_id: str,
    market: Mapping[str, Any],
    raw_trades: Iterable[Mapping[str, Any]],
    structural_cfg: Optional[Mapping[str, Any]] = None,
    ml_cfg: Optional[Mapping[str, Any]] = None,
    prior_cfg: Optional[Mapping[str, Any]] = None,
    stage1_cfg: Optional[Mapping[str, Any]] = None,
    stage2_cfg: Optional[Mapping[str, Any]] = None,
    policy_cfg: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Build a mandatory PRISM decision artifact for one market.

    Returns a fail-closed payload: if required posterior fields cannot be
    produced, `decision` becomes NO_TRADE with explicit reason.
    """

    policy = {
        "min_edge": 0.015,
        "min_confidence": 0.15,
        "uncertainty_ceiling": 0.05,
        "price_buffer": 0.01,
        "max_notional_cents": 500,
        "max_count": 10,
    }
    if policy_cfg:
        policy.update(dict(policy_cfg))

    ticker = str(market.get("ticker") or market.get("market_id") or "")
    if not ticker:
        return {
            "run_id": run_id,
            "ts": _utc_now_iso(),
            "decision": "NO_TRADE",
            "no_trade_reason": "missing_ticker",
            "market_id": None,
            "posterior": None,
        }

    yes_bid = _as_prob(market.get("yes_bid_dollars", market.get("yes_bid")))
    yes_ask = _as_prob(market.get("yes_ask_dollars", market.get("yes_ask")))
    no_bid = _as_prob(market.get("no_bid_dollars", market.get("no_bid")))
    no_ask = _as_prob(market.get("no_ask_dollars", market.get("no_ask")))

    # Fallbacks for asks when one side missing.
    if no_ask is None and yes_bid is not None:
        no_ask = max(0.0, min(1.0, 1.0 - yes_bid))
    if yes_ask is None and no_bid is not None:
        yes_ask = max(0.0, min(1.0, 1.0 - no_bid))

    tape = _extract_trades(raw_trades)

    scfg = {
        "mode": "surrogate_heston",
        "S0": 1.0,
        "K": 1.0,
        "T": 1.0,
        "V0": 0.04,
        "kappa": 1.0,
        "theta": 0.04,
        "xi": 0.2,
        "rho": -0.3,
        "alpha": 0.7,
        "lambda": 0.1,
    }
    if structural_cfg:
        scfg.update(dict(structural_cfg))

    mcfg = {
        "base_prob": 0.5,
        "bias": 0.0,
        "noise_std": 0.0,
        "calibration": 1.0,
        "r_ml": 0.6,
    }
    if ml_cfg:
        mcfg.update(dict(ml_cfg))

    pcfg = {
        "n_str": 20.0,
        "n_ml_eff": 20.0,
        "n_ml_scale": 1.0,
    }
    if prior_cfg:
        pcfg.update(dict(prior_cfg))

    try:
        q_str = float(_compute_q_str_surrogate(scfg))

        # Deterministic ML anchor in live decision path (no RNG dependency).
        p_ml_raw = float(mcfg.get("base_prob", 0.5)) + float(mcfg.get("bias", 0.0))
        p_ml = 0.5 + float(mcfg.get("calibration", 1.0)) * (p_ml_raw - 0.5)
        p_ml = min(max(p_ml, 1e-12), 1.0 - 1e-12)

        r_ml = float(_compute_r_ml(mcfg))
        n_ml = float(_compute_n_ml(r_ml, float(pcfg.get("n_ml_eff", 0.0)), float(pcfg.get("n_ml_scale", 1.0))))

        alpha_str, beta_str = build_structural_beta(q_str, float(pcfg.get("n_str", 0.0)))
        alpha_ml, beta_ml = build_ml_beta(p_ml, n_ml)
        alpha0, beta0 = fuse_priors(alpha_str, beta_str, alpha_ml, beta_ml)

        y_raw = float(sum(t.size for t in tape if t.side == "YES"))
        n_raw = float(sum(t.size for t in tape))
        y_used, n_used = y_raw, n_raw

        if stage1_cfg is not None and bool(stage1_cfg.get("enabled", False)):
            y_used, n_used, _ = apply_behavioral_weights(tape, dict(stage1_cfg))

        if stage2_cfg is not None and bool(stage2_cfg.get("enabled", False)) and "offsets" in str(stage2_cfg.get("mode", "offsets")):
            y_used, n_used = apply_linear_offsets(y_used, n_used, dict(stage2_cfg))

        a, b = beta_binomial_update(alpha0, beta0, y_used, n_used)
        posterior_mean = a / (a + b)
        posterior_var = (a * b) / (((a + b) ** 2) * (a + b + 1.0)) if (a + b) > 0 else 1.0
    except Exception as e:
        return {
            "run_id": run_id,
            "ts": _utc_now_iso(),
            "market_id": ticker,
            "decision": "NO_TRADE",
            "no_trade_reason": f"posterior_failure:{type(e).__name__}",
            "posterior": None,
            "market_snapshot": {
                "yes_bid": yes_bid,
                "yes_ask": yes_ask,
                "no_bid": no_bid,
                "no_ask": no_ask,
            },
        }

    if yes_ask is None or no_ask is None:
        return {
            "run_id": run_id,
            "ts": _utc_now_iso(),
            "market_id": ticker,
            "decision": "NO_TRADE",
            "no_trade_reason": "missing_ask_surface",
            "posterior": {
                "mean_yes": posterior_mean,
                "var": posterior_var,
            },
            "market_snapshot": {
                "yes_bid": yes_bid,
                "yes_ask": yes_ask,
                "no_bid": no_bid,
                "no_ask": no_ask,
            },
        }

    mean_no = 1.0 - posterior_mean
    edge_yes = posterior_mean - float(yes_ask)
    edge_no = mean_no - float(no_ask)

    uceil = float(policy["uncertainty_ceiling"])
    confidence = max(0.0, min(1.0, 1.0 - (posterior_var / max(uceil, 1e-9))))

    side = "yes" if edge_yes >= edge_no else "no"
    best_edge = edge_yes if side == "yes" else edge_no

    if best_edge < float(policy["min_edge"]):
        decision = "NO_TRADE"
        reason = "edge_below_threshold"
    elif confidence < float(policy["min_confidence"]):
        decision = "NO_TRADE"
        reason = "confidence_below_threshold"
    else:
        decision = "TRADE"
        reason = ""

    fair = posterior_mean if side == "yes" else mean_no
    px_cap_prob = max(0.01, min(0.99, fair - float(policy["price_buffer"])))
    max_entry_price_cents = int(round(px_cap_prob * 100.0))

    max_notional = int(policy["max_notional_cents"])
    max_count = int(policy["max_count"])
    count_by_notional = max(1, max_notional // max(max_entry_price_cents, 1))
    confidence_scale = max(0.2, confidence)
    recommended_count = int(max(1, min(max_count, int(round(count_by_notional * confidence_scale)))))

    if decision == "NO_TRADE":
        recommended_count = 0

    artifact_seed = f"{run_id}|{ticker}|{posterior_mean:.8f}|{posterior_var:.8f}|{decision}|{side}|{recommended_count}|{max_entry_price_cents}"
    decision_artifact_id = "prismdec_" + hashlib.sha256(artifact_seed.encode("utf-8")).hexdigest()[:20]

    payload: Dict[str, Any] = {
        "run_id": run_id,
        "decision_artifact_id": decision_artifact_id,
        "ts": _utc_now_iso(),
        "market_id": ticker,
        "decision": decision,
        "no_trade_reason": reason if decision == "NO_TRADE" else None,
        "prior_components": {
            "flat_prior_component": False,
            "ml_anchor_component": True,
            "hybrid_prior_component": True,
            "structural_cfg": scfg,
            "ml_cfg": mcfg,
            "prior_cfg": pcfg,
            "stage1_enabled": bool(stage1_cfg and stage1_cfg.get("enabled")),
            "stage2_enabled": bool(stage2_cfg and stage2_cfg.get("enabled")),
        },
        "likelihood_inputs": {
            "trade_count": len(tape),
            "yes_size_sum": float(sum(t.size for t in tape if t.side == "YES")),
            "total_size_sum": float(sum(t.size for t in tape)),
        },
        "offsets_applied": {
            "dynamic_offsets": bool(stage1_cfg and stage1_cfg.get("enabled")),
            "structural_offsets": bool(stage2_cfg and stage2_cfg.get("enabled")),
            "stage2_mode": (stage2_cfg or {}).get("mode") if stage2_cfg else None,
        },
        "posterior": {
            "mean_yes": posterior_mean,
            "mean_no": mean_no,
            "var": posterior_var,
            "confidence": confidence,
            "edge_yes": edge_yes,
            "edge_no": edge_no,
        },
        "recommendation": {
            "side": side,
            "max_entry_price_cents": max_entry_price_cents,
            "recommended_count": recommended_count,
            "max_notional_cents": max_notional,
        },
        "market_snapshot": {
            "yes_bid": yes_bid,
            "yes_ask": yes_ask,
            "no_bid": no_bid,
            "no_ask": no_ask,
        },
    }

    return payload
