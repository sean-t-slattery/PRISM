from __future__ import annotations

import argparse
import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List


SEVERITY_ORDER = {"OK": 0, "WARN": 1, "ALERT": 2, "SAFE_STOP": 3}


@dataclass
class MonitorSpec:
    monitor_id: str
    monitor_name: str
    metric_key: str
    source_path: str
    warn_threshold: float
    alert_threshold: float
    safe_stop_threshold: float
    comparison: str
    severity_class: str
    fail_safe_on_missing: bool
    default_action: str


def _to_float(v: Any) -> float:
    if isinstance(v, (int, float)):
        return float(v)
    return float(str(v).strip())


def _parse_bool(v: Any) -> bool:
    if isinstance(v, bool):
        return v
    return str(v).strip().lower() in {"1", "true", "yes", "y"}


def load_registry(path: Path) -> List[MonitorSpec]:
    rows: List[MonitorSpec] = []
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(
                MonitorSpec(
                    monitor_id=r["monitor_id"],
                    monitor_name=r["monitor_name"],
                    metric_key=r["metric_key"],
                    source_path=r["source_path"],
                    warn_threshold=_to_float(r["warn_threshold"]),
                    alert_threshold=_to_float(r["alert_threshold"]),
                    safe_stop_threshold=_to_float(r["safe_stop_threshold"]),
                    comparison=r["comparison"].strip(),
                    severity_class=r["severity_class"].strip(),
                    fail_safe_on_missing=_parse_bool(r["fail_safe_on_missing"]),
                    default_action=r["default_action"].strip(),
                )
            )
    return rows


def metric_severity(spec: MonitorSpec, value: float) -> str:
    if spec.comparison != "gt":
        raise ValueError(f"Unsupported comparison '{spec.comparison}' for {spec.monitor_id}")
    if value > spec.safe_stop_threshold:
        return "SAFE_STOP"
    if value > spec.alert_threshold:
        return "ALERT"
    if value > spec.warn_threshold:
        return "WARN"
    return "OK"


def evaluate_monitors(specs: List[MonitorSpec], metrics: Dict[str, Any]) -> Dict[str, Any]:
    monitor_results: List[Dict[str, Any]] = []
    global_sev = "OK"
    reasons: List[str] = []
    highest = 0

    for spec in specs:
        raw = metrics.get(spec.metric_key)
        if raw is None:
            if spec.fail_safe_on_missing:
                sev = "SAFE_STOP"
                reason = f"missing metric {spec.metric_key} (fail-safe active)"
                value = None
            else:
                sev = "WARN"
                reason = f"missing metric {spec.metric_key} (non-fail-safe)"
                value = None
        else:
            value = _to_float(raw)
            sev = metric_severity(spec, value)
            reason = (
                f"value={value} vs warn>{spec.warn_threshold}/"
                f"alert>{spec.alert_threshold}/safe_stop>{spec.safe_stop_threshold}"
            )

        s = SEVERITY_ORDER[sev]
        if s > highest:
            highest = s
            global_sev = sev
        if sev in {"ALERT", "SAFE_STOP"}:
            reasons.append(f"{spec.monitor_id}:{reason}")

        monitor_results.append(
            {
                "monitor_id": spec.monitor_id,
                "monitor_name": spec.monitor_name,
                "metric_key": spec.metric_key,
                "value": value,
                "severity": sev,
                "reason": reason,
                "default_action": spec.default_action,
                "fail_safe_on_missing": spec.fail_safe_on_missing,
                "source_path": spec.source_path,
            }
        )

    global_action = "CONTINUE"
    degraded_mode = False
    allow_strategy_output = True
    manual_reset_required = False

    if global_sev == "WARN":
        global_action = "DEGRADE"
        degraded_mode = True
    elif global_sev == "ALERT":
        global_action = "ALERT"
        degraded_mode = True
    elif global_sev == "SAFE_STOP":
        global_action = "SAFE_STOP"
        degraded_mode = True
        allow_strategy_output = False
        manual_reset_required = True

    return {
        "global_severity": global_sev,
        "global_action": global_action,
        "degraded_mode": degraded_mode,
        "allow_strategy_output": allow_strategy_output,
        "manual_reset_required": manual_reset_required,
        "reasons": reasons,
        "monitor_results": monitor_results,
    }


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Phase 20 reliability monitor evaluator")
    parser.add_argument("--registry", default="PHASE20_MONITOR_REGISTRY.csv")
    parser.add_argument("--input", required=True, help="JSON file containing key-value monitor metrics")
    parser.add_argument("--out", default="runs/phase20_reliability/decision.json")
    parser.add_argument("--out-monitor-results", default="runs/phase20_reliability/monitor_results.json")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]
    registry_path = (repo_root / args.registry).resolve()
    if not registry_path.exists():
        legacy = repo_root / "Phase 20" / "PHASE20_MONITOR_REGISTRY.csv"
        if legacy.exists():
            registry_path = legacy
        else:
            raise FileNotFoundError(f"Monitor registry not found: {registry_path}")

    input_path = (repo_root / args.input).resolve()
    out_path = (repo_root / args.out).resolve()
    out_monitors_path = (repo_root / args.out_monitor_results).resolve()

    specs = load_registry(registry_path)
    metrics = json.loads(input_path.read_text(encoding="utf-8"))

    result = evaluate_monitors(specs, metrics)
    _write_json(out_path, {k: v for k, v in result.items() if k != "monitor_results"})
    _write_json(out_monitors_path, {"monitor_results": result["monitor_results"]})

    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
