from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import struct
import zlib


@dataclass
class BlockCConfig:
    repo_root: Path
    budget_usd: float = 300.0
    fee_per_contract: float = 0.01


OLD_SIGNAL_FAMILIES = {
    "old_directional_edge": "p_final - 0.5",
    "old_abs_edge": "abs(p_final - 0.5)",
    "old_interval_width": "posterior_upper - posterior_lower",
}

NEW_SIGNAL_FAMILIES = {
    "new_confidence_efficiency": "abs(p_final - 0.5) / max(interval_width, eps)",
    "new_center_overlap": "amount of posterior interval crossing 0.5",
    "new_side_confidence": "distance from 0.5 net of half-interval uncertainty",
    "new_lookup_integrity": "lookup_ok as operational reliability signal",
}


def _write_png_rgb(path: Path, rgb: np.ndarray) -> None:
    h, w, c = rgb.shape
    if c != 3:
        raise ValueError("RGB image must have 3 channels")
    raw = b"".join(b"\x00" + rgb[y].astype(np.uint8).tobytes() for y in range(h))
    comp = zlib.compress(raw, level=9)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    path.write_bytes(png)


def _draw_signal_comparison_png(comp: pd.DataFrame, path: Path) -> None:
    width, height = 1200, 700
    img = np.full((height, width, 3), 255, dtype=np.uint8)

    # plot area
    left, right, top, bottom = 90, 40, 40, 100
    pw = width - left - right
    ph = height - top - bottom

    # axes
    img[top:top + ph, left - 1:left + 1] = 0
    img[top + ph - 1:top + ph + 1, left:left + pw] = 0

    vals_mi = comp["mi_bits_median_split"].to_numpy(dtype=float)
    vals_roi = np.nan_to_num(comp["roi_on_spent"].to_numpy(dtype=float), nan=0.0)

    mi_max = float(max(1e-6, np.max(vals_mi) * 1.15))
    roi_abs = float(max(1e-6, np.max(np.abs(vals_roi)) * 1.15))
    n = len(comp)
    bar_w = max(8, int(pw / max(1, n * 2)))

    for i in range(n):
        cx = left + int((i + 0.5) * pw / n)
        h_mi = int((vals_mi[i] / mi_max) * (ph * 0.9))
        y0 = top + ph - h_mi
        color = np.array([76, 120, 168], dtype=np.uint8) if comp.iloc[i]["family_group"] == "old" else np.array([245, 133, 24], dtype=np.uint8)
        img[y0:top + ph, max(left, cx - bar_w // 2):min(left + pw, cx + bar_w // 2)] = color

    # ROI line on centered vertical scale
    y_mid = top + ph // 2
    img[y_mid - 1:y_mid + 1, left:left + pw] = np.array([180, 180, 180], dtype=np.uint8)
    points = []
    for i in range(n):
        cx = left + int((i + 0.5) * pw / n)
        y = int(y_mid - (vals_roi[i] / roi_abs) * (ph * 0.4))
        points.append((cx, y))

    for (x1, y1), (x2, y2) in zip(points[:-1], points[1:]):
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for t in range(steps + 1):
            x = int(x1 + (x2 - x1) * t / steps)
            y = int(y1 + (y2 - y1) * t / steps)
            if 0 <= x < width and 0 <= y < height:
                img[max(0, y - 2):min(height, y + 2), max(0, x - 2):min(width, x + 2)] = np.array([84, 162, 75], dtype=np.uint8)

    _write_png_rgb(path, img)


def _safe_auc(y: np.ndarray, s: np.ndarray) -> float:
    y = y.astype(float)
    s = s.astype(float)
    pos = s[y == 1]
    neg = s[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    wins = 0.0
    ties = 0.0
    for p in pos:
        wins += float(np.sum(p > neg))
        ties += float(np.sum(p == neg))
    return (wins + 0.5 * ties) / (len(pos) * len(neg))


def _mutual_information_binary(y: np.ndarray, x: np.ndarray) -> float:
    """Empirical MI(Y;X) where X is binary."""
    y = y.astype(int)
    x = x.astype(int)
    n = len(y)
    if n == 0:
        return float("nan")
    mi = 0.0
    for yv in (0, 1):
        for xv in (0, 1):
            pxy = np.mean((y == yv) & (x == xv))
            if pxy <= 0:
                continue
            py = np.mean(y == yv)
            px = np.mean(x == xv)
            if py <= 0 or px <= 0:
                continue
            mi += pxy * np.log2(pxy / (py * px))
    return float(mi)


def _load_inputs(repo_root: Path) -> pd.DataFrame:
    preferred = repo_root / "runs" / "BLOCK_B_20260311T071724Z" / "stage7_remediated_inputs" / "RESOLVED_MARKET_LABELS_REMEDIATED.csv"
    fallback = repo_root / "data" / "remediation" / "block_b" / "remediated_resolution_enriched_dataset.csv"
    path = preferred if preferred.exists() else fallback
    df = pd.read_csv(path)
    df = df[df["resolved_label"].notna()].copy()
    df["resolved_label"] = df["resolved_label"].astype(int)
    df["lookup_ok"] = df["lookup_ok"].fillna(False).astype(bool)
    return df


def _build_signal_frame(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["interval_width"] = (out["posterior_upper"] - out["posterior_lower"]).clip(lower=1e-8)
    out["old_directional_edge"] = out["p_final"] - 0.5
    out["old_abs_edge"] = out["old_directional_edge"].abs()
    out["old_interval_width"] = out["interval_width"]

    out["new_confidence_efficiency"] = out["old_abs_edge"] / out["interval_width"]
    overlap_low = np.maximum(out["posterior_lower"], 0.5)
    overlap_high = np.minimum(out["posterior_upper"], 0.5)
    out["new_center_overlap"] = np.maximum(0.0, overlap_high - overlap_low)
    out["new_side_confidence"] = out["old_abs_edge"] - 0.5 * out["interval_width"]
    out["new_lookup_integrity"] = out["lookup_ok"].astype(float)

    return out


def _simulate_budget(df: pd.DataFrame, signal_col: str, cfg: BlockCConfig) -> Dict[str, float]:
    d = df.copy()
    signal = d[signal_col].to_numpy(dtype=float)

    if signal_col == "new_lookup_integrity":
        side_yes = d["p_final"].to_numpy(dtype=float) >= 0.5
        score = np.where(d[signal_col].to_numpy(dtype=float) > 0.5, np.abs(d["p_final"] - 0.5), -1.0)
    elif signal_col in ("old_interval_width", "new_center_overlap"):
        side_yes = d["p_final"].to_numpy(dtype=float) >= 0.5
        score = -signal
    else:
        side_yes = signal >= 0
        score = np.abs(signal)

    d["side_yes"] = side_yes
    d["score"] = score

    d = d[d["score"] > 0].sort_values("score", ascending=False)

    capital = cfg.budget_usd
    spent = 0.0
    pnl = 0.0
    trades = 0
    wins = 0

    for _, r in d.iterrows():
        price = float(r["p_final"] if r["side_yes"] else (1.0 - r["p_final"]))
        cost = price + cfg.fee_per_contract
        if spent + cost > capital:
            continue
        y = int(r["resolved_label"])
        payout = 1.0 if ((r["side_yes"] and y == 1) or ((not r["side_yes"]) and y == 0)) else 0.0
        trade_pnl = payout - cost
        spent += cost
        pnl += trade_pnl
        trades += 1
        wins += int(payout > 0.0)

    return {
        "budget_usd": float(cfg.budget_usd),
        "capital_spent_usd": float(spent),
        "trades_under_budget": int(trades),
        "realized_pnl_usd": float(pnl),
        "roi_on_spent": float(pnl / spent) if spent > 0 else float("nan"),
        "hit_rate": float(wins / trades) if trades > 0 else float("nan"),
    }


def run_block_c_signal_research(cfg: BlockCConfig) -> Dict[str, Path]:
    repo_root = cfg.repo_root
    raw = _load_inputs(repo_root)
    df = _build_signal_frame(raw)

    signal_order: List[Tuple[str, str]] = [
        ("old", "old_directional_edge"),
        ("old", "old_abs_edge"),
        ("old", "old_interval_width"),
        ("new", "new_confidence_efficiency"),
        ("new", "new_center_overlap"),
        ("new", "new_side_confidence"),
        ("new", "new_lookup_integrity"),
    ]

    rows: List[Dict[str, object]] = []
    y = df["resolved_label"].to_numpy(dtype=int)

    for family, col in signal_order:
        vals = df[col].to_numpy(dtype=float)
        auc = _safe_auc(y, vals)
        binary_high = (vals >= np.nanmedian(vals)).astype(int)
        mi_bits = _mutual_information_binary(y, binary_high)
        budget_stats = _simulate_budget(df, col, cfg)

        rows.append(
            {
                "family_group": family,
                "signal_family": col,
                "definition": (OLD_SIGNAL_FAMILIES.get(col) or NEW_SIGNAL_FAMILIES.get(col) or ""),
                "n_markets": int(len(df)),
                "auc": float(auc),
                "mi_bits_median_split": float(mi_bits),
                **budget_stats,
            }
        )

    comp = pd.DataFrame(rows).sort_values(["family_group", "mi_bits_median_split", "auc"], ascending=[True, False, False])

    csv_path = repo_root / "REMEDIATION_BLOCK_C_OLD_VS_NEW_COMPARISON.csv"
    comp.to_csv(csv_path, index=False)

    # Markdown audit
    audit_md = repo_root / "REMEDIATION_BLOCK_C_SIGNAL_AUDIT.md"
    with audit_md.open("w", encoding="utf-8") as f:
        f.write("# Remediation Block C — Signal Audit\n\n")
        f.write("## Scope\n")
        f.write("- Inputs: `data/remediation/block_b/*` and `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/*`\n")
        f.write(f"- Resolved sample size: {len(df)} markets\n")
        f.write(f"- Budget constraint used for failure-mode testing: ${cfg.budget_usd:.0f}\n\n")
        f.write("## Audit objective\n")
        f.write("Compare legacy signal families against materially distinct Block C signals by information content and budget-constrained trading behavior.\n\n")

        f.write("## Key findings\n")
        top_new = comp[comp["family_group"] == "new"].sort_values("mi_bits_median_split", ascending=False).head(1)
        top_old = comp[comp["family_group"] == "old"].sort_values("mi_bits_median_split", ascending=False).head(1)
        if not top_new.empty and not top_old.empty:
            tn = top_new.iloc[0]
            to = top_old.iloc[0]
            f.write(f"- Strongest old signal by MI: `{to['signal_family']}` ({to['mi_bits_median_split']:.4f} bits).\n")
            f.write(f"- Strongest new signal by MI: `{tn['signal_family']}` ({tn['mi_bits_median_split']:.4f} bits).\n")
        f.write("- New families are structurally different (uncertainty normalization, center-overlap ambiguity, side-confidence net of uncertainty, and lookup-integrity gating).\n")
        f.write("- Budget-limited failure modes are measured using realized PnL/ROI with hard capital spend cap.\n\n")

        f.write("## Failure modes under $300 cap\n")
        f.write("1. **Concentration risk**: high-score concentration can over-allocate into a handful of contracts.\n")
        f.write("2. **Pricing friction sensitivity**: low-edge trades degrade quickly under per-contract fee assumptions.\n")
        f.write("3. **Uncertainty misread**: wide posteriors can look directional but be too diffuse for robust deployment.\n")
        f.write("4. **Operational integrity risk**: markets with failed lookup metadata can contaminate ranking quality.\n\n")

        f.write("## Full comparison table\n\n")
        f.write("```csv\n")
        f.write(comp.to_csv(index=False))
        f.write("```\n")

    lib_md = repo_root / "REMEDIATION_BLOCK_C_NEW_SIGNAL_LIBRARY.md"
    with lib_md.open("w", encoding="utf-8") as f:
        f.write("# Remediation Block C — New Signal Library\n\n")
        f.write("These are materially distinct from legacy `p_final`/edge-only families.\n\n")
        for name, desc in NEW_SIGNAL_FAMILIES.items():
            f.write(f"## {name}\n")
            f.write(f"- Definition: {desc}\n")
            f.write("- Information-content intent: capture uncertainty structure and operational reliability, not just posterior direction.\n")
            f.write("- Expected failure mode: can underperform when posterior intervals are miscalibrated or data quality labels are stale.\n\n")

    png_path = repo_root / "REMEDIATION_BLOCK_C_SIGNAL_COMPARISON.png"
    sidecar_path = repo_root / "REMEDIATION_BLOCK_C_SIGNAL_COMPARISON_SIDECAR.json"

    fig_df = comp.copy()
    fig_df["label"] = fig_df["family_group"] + ":" + fig_df["signal_family"]
    _draw_signal_comparison_png(fig_df, png_path)

    sidecar = {
        "source": {
            "primary": "runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv",
            "fallback": "data/remediation/block_b/remediated_resolution_enriched_dataset.csv",
        },
        "scope": "Resolved Block B remediated markets with posterior + resolution labels",
        "freshness": "Point-in-time snapshot from BLOCK_B_20260311T071724Z",
        "decision_question": "Which signal families provide materially better information-content and more resilient behavior under a strict $300 deployment cap?",
        "interpretation": "Higher MI indicates stronger label association after median split; ROI line shows economic fragility/robustness under constrained capital and fee friction.",
    }
    sidecar_path.write_text(json.dumps(sidecar, indent=2), encoding="utf-8")

    return {
        "comparison_csv": csv_path,
        "audit_md": audit_md,
        "library_md": lib_md,
        "comparison_png": png_path,
        "comparison_sidecar": sidecar_path,
    }
