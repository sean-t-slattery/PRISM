from __future__ import annotations

import json
from pathlib import Path

from reliability_monitor import evaluate_monitors, load_registry


FIXTURES = [
    ("warn", "scripts/phase20/fixtures/warn_fixture.json"),
    ("alert", "scripts/phase20/fixtures/alert_fixture.json"),
    ("safe_stop", "scripts/phase20/fixtures/safe_stop_fixture.json"),
]


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_examples_md(path: Path, sections: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def _resolve_registry(repo_root: Path) -> Path:
    root = repo_root / "PHASE20_MONITOR_REGISTRY.csv"
    if root.exists():
        return root
    legacy = repo_root / "Phase 20" / "PHASE20_MONITOR_REGISTRY.csv"
    if legacy.exists():
        return legacy
    raise FileNotFoundError("PHASE20 monitor registry not found in root or Phase 20 directory")


def run_demo(repo_root: Path) -> dict:
    registry = _resolve_registry(repo_root)
    specs = load_registry(registry)

    out_root = repo_root / "runs" / "phase20_reliability"
    summaries = {}
    md_lines = [
        "# PHASE20_ALERT_EXAMPLES",
        "",
        "Generated from fixture-based reliability demo.",
        "",
        "No live trading actions are executed.",
    ]

    for name, rel in FIXTURES:
        fixture_path = repo_root / rel
        metrics = json.loads(fixture_path.read_text(encoding="utf-8"))
        result = evaluate_monitors(specs, metrics)

        _write_json(out_root / f"{name}_decision.json", {k: v for k, v in result.items() if k != "monitor_results"})
        _write_json(out_root / f"{name}_monitor_results.json", {"monitor_results": result["monitor_results"]})

        summaries[name] = {
            "global_severity": result["global_severity"],
            "global_action": result["global_action"],
            "allow_strategy_output": result["allow_strategy_output"],
            "degraded_mode": result["degraded_mode"],
        }

        md_lines.extend(
            [
                "",
                f"## {name.upper()} fixture",
                f"- global_severity: `{result['global_severity']}`",
                f"- global_action: `{result['global_action']}`",
                f"- allow_strategy_output: `{result['allow_strategy_output']}`",
                f"- degraded_mode: `{result['degraded_mode']}`",
                "- reasons:",
            ]
        )
        if result["reasons"]:
            md_lines.extend([f"  - {r}" for r in result["reasons"]])
        else:
            md_lines.append("  - none")

    _write_json(out_root / "demo_summary.json", summaries)
    _write_examples_md(repo_root / "PHASE20_ALERT_EXAMPLES.md", md_lines)
    _write_examples_md(repo_root / "Phase 20" / "PHASE20_ALERT_EXAMPLES.md", md_lines)
    return summaries


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    summary = run_demo(repo_root)
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
