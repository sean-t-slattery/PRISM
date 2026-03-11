from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


@dataclass
class BlockBConfig:
    runs_root: str = "runs"
    out_root: str = "data/remediation/block_b"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _norm_label(raw_result: Any) -> Optional[int]:
    if not isinstance(raw_result, str):
        return None
    r = raw_result.strip().lower()
    if r in {"yes", "y", "true", "1"}:
        return 1
    if r in {"no", "n", "false", "0"}:
        return 0
    return None


def _read_sources() -> pd.DataFrame:
    src_rows: List[pd.DataFrame] = []

    p1 = "archive/remediation_block_a/data_phase9/prism-data/resolved_prism_posterior_kalshi_ready.csv"
    df1 = pd.read_csv(p1)
    src_rows.append(
        pd.DataFrame(
            {
                "market_id": df1["market_ticker"].astype(str),
                "timestamp": df1["timestamp"],
                "p_final": pd.to_numeric(df1["prism_posterior"], errors="coerce"),
                "posterior_lower": pd.to_numeric(df1.get("posterior_lower"), errors="coerce"),
                "posterior_upper": pd.to_numeric(df1.get("posterior_upper"), errors="coerce"),
                "source_file": p1,
                "source_kind": "resolved_prism_posterior_kalshi_ready",
                "model_version": df1.get("model_version", ""),
            }
        )
    )

    p2 = "archive/remediation_block_a/data_phase9/prism-data/prism_posterior_kalshi_ready.csv"
    df2 = pd.read_csv(p2)
    src_rows.append(
        pd.DataFrame(
            {
                "market_id": df2["market_ticker"].astype(str),
                "timestamp": df2["timestamp"],
                "p_final": pd.to_numeric(df2["posterior_probability"], errors="coerce"),
                "posterior_lower": np.nan,
                "posterior_upper": np.nan,
                "source_file": p2,
                "source_kind": "prism_posterior_kalshi_ready",
                "model_version": df2.get("model_source", ""),
            }
        )
    )

    merged = pd.concat(src_rows, ignore_index=True)
    merged["source_priority"] = merged["source_kind"].map(
        {
            "resolved_prism_posterior_kalshi_ready": 0,
            "prism_posterior_kalshi_ready": 1,
        }
    )

    merged = merged.sort_values(["market_id", "source_priority", "timestamp"], ascending=[True, True, False])
    merged = merged.drop_duplicates(subset=["market_id"], keep="first").reset_index(drop=True)
    merged = merged.drop(columns=["source_priority"])
    return merged


def build_block_b_upstream_inputs(cfg: BlockBConfig) -> Dict[str, Any]:
    os.makedirs(cfg.out_root, exist_ok=True)

    inputs = _read_sources()
    inputs_path = os.path.join(cfg.out_root, "phase9_canonical_upstream_inputs.csv")
    inputs.to_csv(inputs_path, index=False)

    rest = KalshiRestClient(require_auth=False)

    lookup_rows: List[Dict[str, Any]] = []
    merged_rows: List[Dict[str, Any]] = []

    for _, r in inputs.iterrows():
        market_id = str(r["market_id"])
        record: Dict[str, Any] = {
            "market_id": market_id,
            "timestamp": r.get("timestamp"),
            "p_final": float(r["p_final"]) if pd.notna(r["p_final"]) else np.nan,
            "posterior_lower": r.get("posterior_lower"),
            "posterior_upper": r.get("posterior_upper"),
            "source_kind": r.get("source_kind"),
            "source_file": r.get("source_file"),
            "model_version": r.get("model_version"),
            "lookup_ok": False,
            "lookup_error": "",
            "status": "",
            "close_time": "",
            "raw_result": "",
            "resolved_label": np.nan,
        }
        try:
            data = rest._request_json(f"/markets/{market_id}", params=None)
            m = data.get("market", data)
            status = str(m.get("status", "")).lower()
            close_time = m.get("close_time") or m.get("expiration_time") or ""
            raw_result = m.get("result") or m.get("settlement") or m.get("outcome") or ""
            y = _norm_label(raw_result)

            record["lookup_ok"] = True
            record["status"] = status
            record["close_time"] = close_time
            record["raw_result"] = str(raw_result)
            record["resolved_label"] = float(y) if y is not None else np.nan
            lookup_rows.append(
                {
                    "market_id": market_id,
                    "lookup_ok": True,
                    "status": status,
                    "close_time": close_time,
                    "raw_result": str(raw_result),
                }
            )
        except Exception as e:
            err = f"{type(e).__name__}: {e}"
            record["lookup_error"] = err
            lookup_rows.append({"market_id": market_id, "lookup_ok": False, "error": err})

        merged_rows.append(record)

    merged = pd.DataFrame(merged_rows)
    lookup = pd.DataFrame(lookup_rows)

    resolved = merged[merged["resolved_label"].notna()].copy()
    resolved["resolved_label"] = resolved["resolved_label"].astype(int)

    remediated_all_path = os.path.join(cfg.out_root, "remediated_resolution_enriched_dataset.csv")
    remediated_resolved_path = os.path.join(cfg.out_root, "remediated_resolved_dataset.csv")
    lookup_path = os.path.join(cfg.out_root, "kalshi_resolution_lookup.csv")

    merged.to_csv(remediated_all_path, index=False)
    resolved.to_csv(remediated_resolved_path, index=False)
    lookup.to_csv(lookup_path, index=False)

    run_id = f"BLOCK_B_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    run_stage7_dir = os.path.join(cfg.runs_root, run_id, "stage7_remediated_inputs")
    os.makedirs(run_stage7_dir, exist_ok=True)
    resolved.to_csv(os.path.join(run_stage7_dir, "RESOLVED_MARKET_LABELS_REMEDIATED.csv"), index=False)
    merged.to_csv(os.path.join(run_stage7_dir, "UPSTREAM_INPUTS_ENRICHED.csv"), index=False)

    p = pd.to_numeric(resolved["p_final"], errors="coerce")
    y = pd.to_numeric(resolved["resolved_label"], errors="coerce")
    stats = {
        "generated_at": _utc_now_iso(),
        "run_id": run_id,
        "rows_inputs_total": int(len(inputs)),
        "rows_lookup_ok": int(merged["lookup_ok"].sum()),
        "rows_lookup_failed": int((~merged["lookup_ok"]).sum()),
        "rows_resolved_labeled": int(len(resolved)),
        "coverage_labeled_over_inputs": float(len(resolved) / len(inputs)) if len(inputs) else 0.0,
        "label_yes_n": int((y == 1).sum()),
        "label_no_n": int((y == 0).sum()),
        "label_yes_rate": float((y == 1).mean()) if len(y) else np.nan,
        "p_mean": float(p.mean()) if len(p) else np.nan,
        "p_std": float(p.std(ddof=1)) if len(p) > 1 else np.nan,
        "p_min": float(p.min()) if len(p) else np.nan,
        "p_q25": float(p.quantile(0.25)) if len(p) else np.nan,
        "p_median": float(p.quantile(0.50)) if len(p) else np.nan,
        "p_q75": float(p.quantile(0.75)) if len(p) else np.nan,
        "p_max": float(p.max()) if len(p) else np.nan,
        "p_bin_counts": {
            "[0.00,0.10)": int(((p >= 0.0) & (p < 0.10)).sum()),
            "[0.10,0.25)": int(((p >= 0.10) & (p < 0.25)).sum()),
            "[0.25,0.40)": int(((p >= 0.25) & (p < 0.40)).sum()),
            "[0.40,0.55)": int(((p >= 0.40) & (p < 0.55)).sum()),
            "[0.55,0.70)": int(((p >= 0.55) & (p < 0.70)).sum()),
            "[0.70,1.00]": int(((p >= 0.70) & (p <= 1.0)).sum()),
        },
        "missingness": {
            "p_final_missing": int(merged["p_final"].isna().sum()),
            "status_missing": int((merged["status"].astype(str).str.len() == 0).sum()),
            "close_time_missing": int((merged["close_time"].astype(str).str.len() == 0).sum()),
            "raw_result_missing": int((merged["raw_result"].astype(str).str.len() == 0).sum()),
            "resolved_label_missing": int(merged["resolved_label"].isna().sum()),
        },
        "paths": {
            "canonical_upstream_inputs": inputs_path,
            "resolution_lookup": lookup_path,
            "enriched_dataset": remediated_all_path,
            "resolved_dataset": remediated_resolved_path,
            "run_stage7_remediated_inputs": run_stage7_dir,
        },
    }

    with open(os.path.join(cfg.out_root, "stats.json"), "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)

    return stats


if __name__ == "__main__":
    stats = build_block_b_upstream_inputs(BlockBConfig())
    print(json.dumps(stats, indent=2))
