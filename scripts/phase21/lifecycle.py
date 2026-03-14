from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REQUIRED_STATES = [
    "OPERABLE",
    "WATCH",
    "REVISE",
    "QUARANTINED",
    "RETIRED",
    "RESEARCH_FIX_HERE",
    "RESEARCH_TRY_ELSEWHERE",
    "RESEARCH_TRY_SOMETHING_NEW",
]

STATE_ALIASES = {
    "active": "OPERABLE",
    "operable": "OPERABLE",
    "watch": "WATCH",
    "watchlist": "WATCH",
    "revise": "REVISE",
    "candidate": "REVISE",
    "research": "REVISE",
    "quarantined": "QUARANTINED",
    "retired": "RETIRED",
    "research_fix_here": "RESEARCH_FIX_HERE",
    "research_try_elsewhere": "RESEARCH_TRY_ELSEWHERE",
    "research_try_something_new": "RESEARCH_TRY_SOMETHING_NEW",
}


TRANSITION_RULES: List[Dict[str, str]] = [
    {
        "rule_id": "R1",
        "from_state": "REVISE",
        "to_state": "OPERABLE",
        "condition": "sample_size>=30 AND pnl_mean>=0.02 AND drawdown<=0.10 AND hit_rate>=0.55 AND policy_breach=false",
        "action": "promote",
        "audit_reason_code": "PROMOTION_READY",
    },
    {
        "rule_id": "R2",
        "from_state": "OPERABLE",
        "to_state": "WATCH",
        "condition": "forward_weakness OR replay_forward_divergence OR repeated_monitor_alerts>=2 OR failure_mode_cluster=true",
        "action": "demote",
        "audit_reason_code": "PERFORMANCE_OR_STABILITY_DECAY",
    },
    {
        "rule_id": "R3",
        "from_state": "WATCH",
        "to_state": "REVISE",
        "condition": "stability_degradation OR insufficient_support",
        "action": "revise",
        "audit_reason_code": "REQUIRES_REVISION",
    },
    {
        "rule_id": "R4",
        "from_state": "OPERABLE|WATCH|REVISE",
        "to_state": "QUARANTINED",
        "condition": "policy_breach OR drawdown>0.20 OR data_quality=FAIL OR lineage_contradiction_count>0",
        "action": "quarantine",
        "audit_reason_code": "SAFETY_BREACH",
    },
    {
        "rule_id": "R5",
        "from_state": "QUARANTINED",
        "to_state": "RESEARCH_FIX_HERE",
        "condition": "research_ticket_open=true AND (policy_breach OR lineage_contradiction_count>0)",
        "action": "route_research",
        "audit_reason_code": "FIX_HERE",
    },
    {
        "rule_id": "R6",
        "from_state": "QUARANTINED",
        "to_state": "RESEARCH_TRY_ELSEWHERE",
        "condition": "research_ticket_open=true AND (capital_infeasible OR concentration_risk OR execution_feasibility_fail)",
        "action": "route_research",
        "audit_reason_code": "TRY_ELSEWHERE",
    },
    {
        "rule_id": "R7",
        "from_state": "QUARANTINED",
        "to_state": "RESEARCH_TRY_SOMETHING_NEW",
        "condition": "research_ticket_open=true AND not(FIX_HERE or TRY_ELSEWHERE)",
        "action": "route_research",
        "audit_reason_code": "TRY_SOMETHING_NEW",
    },
    {
        "rule_id": "R8",
        "from_state": "WATCH",
        "to_state": "RETIRED",
        "condition": "repeated_monitor_alerts>=5 AND sample_size>=30",
        "action": "retire",
        "audit_reason_code": "REPEATED_FAILURE",
    },
    {
        "rule_id": "R9",
        "from_state": "RESEARCH_FIX_HERE|RESEARCH_TRY_ELSEWHERE|RESEARCH_TRY_SOMETHING_NEW",
        "to_state": "REVISE",
        "condition": "remediation_complete=true",
        "action": "return_to_revision",
        "audit_reason_code": "RESEARCH_COMPLETE",
    },
    {
        "rule_id": "R10",
        "from_state": "*",
        "to_state": "NO_CHANGE",
        "condition": "none of the above",
        "action": "retain",
        "audit_reason_code": "HOLD_STATE",
    },
]


RESEARCH_ROUTING_RULES = [
    {
        "priority": "P0",
        "when": "next_state=RESEARCH_FIX_HERE",
        "route": "PRISM-research-fix-here",
        "required_artifacts": "ROOT_CAUSE_NOTE.md|CONTAINMENT_CHECKLIST.md|REVALIDATION_PLAN.md",
    },
    {
        "priority": "P1",
        "when": "next_state=RESEARCH_TRY_ELSEWHERE",
        "route": "PRISM-research-try-elsewhere",
        "required_artifacts": "ALTERNATE_MARKET_PLAN.md|CAPITAL_FEASIBILITY_REVIEW.md|RETEST_REPORT.md",
    },
    {
        "priority": "P2",
        "when": "next_state=RESEARCH_TRY_SOMETHING_NEW",
        "route": "PRISM-research-try-new",
        "required_artifacts": "NEW_HYPOTHESIS_NOTE.md|EXPERIMENT_DESIGN.md|ENTRY_CRITERIA.md",
    },
]


@dataclass
class CandidateEvidence:
    strategy_id: str
    prior_state: str
    sample_size: int
    pnl_mean: float
    drawdown: float
    hit_rate: float
    policy_breach: bool
    data_quality: str
    research_ticket_open: bool
    forward_weakness: bool
    replay_forward_divergence: bool
    capital_infeasible: bool
    concentration_risk: bool
    repeated_monitor_alerts: int
    failure_mode_cluster: bool
    stability_degradation: bool
    insufficient_support: bool
    remediation_complete: bool
    lineage_contradiction_count: int
    execution_feasibility_fail: bool


@dataclass
class TransitionDecision:
    strategy_id: str
    prior_state: str
    next_state: str
    action: str
    reason_codes: List[str]
    route: str
    priority: str
    ticket_required: bool


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _to_float(v: Any, default: float = 0.0) -> float:
    try:
        return float(v)
    except Exception:
        return default


def _to_int(v: Any, default: int = 0) -> int:
    try:
        return int(float(v))
    except Exception:
        return default


def _to_bool(v: Any, default: bool = False) -> bool:
    if isinstance(v, bool):
        return v
    if v is None:
        return default
    return str(v).strip().lower() in {"1", "true", "yes", "y"}


def _normalize_state(state: str) -> str:
    s = str(state or "").strip()
    if s in REQUIRED_STATES:
        return s
    return STATE_ALIASES.get(s.lower(), "REVISE")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _write_csv(path: Path, rows: List[Dict[str, Any]], fieldnames: List[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_md(path: Path, lines: List[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _route_for_quarantine(e: CandidateEvidence) -> tuple[str, str, List[str]]:
    if e.policy_breach or e.lineage_contradiction_count > 0:
        return "RESEARCH_FIX_HERE", "PRISM-research-fix-here", ["FIX_HERE"]
    if e.capital_infeasible or e.concentration_risk or e.execution_feasibility_fail:
        return "RESEARCH_TRY_ELSEWHERE", "PRISM-research-try-elsewhere", ["TRY_ELSEWHERE"]
    return "RESEARCH_TRY_SOMETHING_NEW", "PRISM-research-try-new", ["TRY_SOMETHING_NEW"]


def evaluate_candidate(e: CandidateEvidence) -> TransitionDecision:
    prior = _normalize_state(e.prior_state)

    severe_breach = (
        e.policy_breach
        or e.drawdown > 0.20
        or e.data_quality.upper() == "FAIL"
        or e.lineage_contradiction_count > 0
    )

    if severe_breach and prior in {"OPERABLE", "WATCH", "REVISE"}:
        reasons: List[str] = []
        if e.policy_breach:
            reasons.append("POLICY_BREACH")
        if e.drawdown > 0.20:
            reasons.append("DRAWDOWN_LIMIT_EXCEEDED")
        if e.data_quality.upper() == "FAIL":
            reasons.append("DATA_QUALITY_FAIL")
        if e.lineage_contradiction_count > 0:
            reasons.append("LINEAGE_CONTRADICTION")
        return TransitionDecision(
            strategy_id=e.strategy_id,
            prior_state=prior,
            next_state="QUARANTINED",
            action="quarantine",
            reason_codes=reasons,
            route="PRISM-research-fix-here",
            priority="P0",
            ticket_required=True,
        )

    if (
        prior == "REVISE"
        and e.sample_size >= 30
        and e.pnl_mean >= 0.02
        and e.drawdown <= 0.10
        and e.hit_rate >= 0.55
        and not e.policy_breach
    ):
        return TransitionDecision(
            strategy_id=e.strategy_id,
            prior_state=prior,
            next_state="OPERABLE",
            action="promote",
            reason_codes=["PROMOTION_READY"],
            route="none",
            priority="none",
            ticket_required=False,
        )

    if (
        prior == "OPERABLE"
        and (e.forward_weakness or e.replay_forward_divergence or e.repeated_monitor_alerts >= 2 or e.failure_mode_cluster)
    ):
        reasons: List[str] = []
        if e.forward_weakness:
            reasons.append("FORWARD_WEAKNESS")
        if e.replay_forward_divergence:
            reasons.append("REPLAY_FORWARD_DIVERGENCE")
        if e.repeated_monitor_alerts >= 2:
            reasons.append("REPEATED_ALERTS")
        if e.failure_mode_cluster:
            reasons.append("FAILURE_MODE_CLUSTER")
        return TransitionDecision(
            strategy_id=e.strategy_id,
            prior_state=prior,
            next_state="WATCH",
            action="demote",
            reason_codes=reasons,
            route="PRISM-research-fix-here",
            priority="P1",
            ticket_required=True,
        )

    if prior == "WATCH" and e.repeated_monitor_alerts >= 5 and e.sample_size >= 30:
        return TransitionDecision(
            strategy_id=e.strategy_id,
            prior_state=prior,
            next_state="RETIRED",
            action="retire",
            reason_codes=["REPEATED_FAILURE"],
            route="none",
            priority="none",
            ticket_required=False,
        )

    if prior == "WATCH" and (e.stability_degradation or e.insufficient_support):
        reasons = []
        if e.stability_degradation:
            reasons.append("STABILITY_DEGRADATION")
        if e.insufficient_support:
            reasons.append("INSUFFICIENT_SUPPORT")
        return TransitionDecision(
            strategy_id=e.strategy_id,
            prior_state=prior,
            next_state="REVISE",
            action="revise",
            reason_codes=reasons,
            route="PRISM-research-fix-here",
            priority="P1",
            ticket_required=True,
        )

    if prior == "QUARANTINED" and e.research_ticket_open:
        next_state, route, reason = _route_for_quarantine(e)
        return TransitionDecision(
            strategy_id=e.strategy_id,
            prior_state=prior,
            next_state=next_state,
            action="route_research",
            reason_codes=reason,
            route=route,
            priority="P0" if next_state == "RESEARCH_FIX_HERE" else "P1" if next_state == "RESEARCH_TRY_ELSEWHERE" else "P2",
            ticket_required=True,
        )

    if prior in {"RESEARCH_FIX_HERE", "RESEARCH_TRY_ELSEWHERE", "RESEARCH_TRY_SOMETHING_NEW"} and e.remediation_complete:
        return TransitionDecision(
            strategy_id=e.strategy_id,
            prior_state=prior,
            next_state="REVISE",
            action="return_to_revision",
            reason_codes=["RESEARCH_COMPLETE"],
            route="PRISM-research-fix-here",
            priority="P2",
            ticket_required=True,
        )

    return TransitionDecision(
        strategy_id=e.strategy_id,
        prior_state=prior,
        next_state=prior,
        action="retain",
        reason_codes=["HOLD_STATE"],
        route="none",
        priority="none",
        ticket_required=False,
    )


def run_lifecycle_automation(
    repo_root: Path,
    evidence_rows: List[Dict[str, Any]],
    run_label: str = "demo",
    emit_root_artifacts: bool = True,
) -> Dict[str, Any]:
    ts = _utc_now_iso()
    run_dir = repo_root / "runs" / "phase21_lifecycle" / run_label
    run_dir.mkdir(parents=True, exist_ok=True)

    evidences: List[CandidateEvidence] = []
    for r in evidence_rows:
        evidences.append(
            CandidateEvidence(
                strategy_id=str(r.get("strategy_id", "UNKNOWN")),
                prior_state=_normalize_state(str(r.get("prior_state", "REVISE"))),
                sample_size=_to_int(r.get("sample_size", 0)),
                pnl_mean=_to_float(r.get("pnl_mean", 0.0)),
                drawdown=_to_float(r.get("drawdown", 0.0)),
                hit_rate=_to_float(r.get("hit_rate", 0.0)),
                policy_breach=_to_bool(r.get("policy_breach", False)),
                data_quality=str(r.get("data_quality", "PASS")),
                research_ticket_open=_to_bool(r.get("research_ticket_open", False)),
                forward_weakness=_to_bool(r.get("forward_weakness", False)),
                replay_forward_divergence=_to_bool(r.get("replay_forward_divergence", False)),
                capital_infeasible=_to_bool(r.get("capital_infeasible", False)),
                concentration_risk=_to_bool(r.get("concentration_risk", False)),
                repeated_monitor_alerts=_to_int(r.get("repeated_monitor_alerts", 0)),
                failure_mode_cluster=_to_bool(r.get("failure_mode_cluster", False)),
                stability_degradation=_to_bool(r.get("stability_degradation", False)),
                insufficient_support=_to_bool(r.get("insufficient_support", False)),
                remediation_complete=_to_bool(r.get("remediation_complete", False)),
                lineage_contradiction_count=_to_int(r.get("lineage_contradiction_count", 0)),
                execution_feasibility_fail=_to_bool(r.get("execution_feasibility_fail", False)),
            )
        )

    decisions = [evaluate_candidate(e) for e in evidences]

    transition_rows: List[Dict[str, Any]] = []
    research_rows: List[Dict[str, Any]] = []
    quarantine_rows: List[Dict[str, Any]] = []
    dashboard_rows: List[Dict[str, Any]] = []

    for e, d in zip(evidences, decisions):
        transition_rows.append(
            {
                "ts_utc": ts,
                "strategy_id": d.strategy_id,
                "prior_state": d.prior_state,
                "next_state": d.next_state,
                "action": d.action,
                "reason_codes": "|".join(d.reason_codes),
                "sample_size": e.sample_size,
                "pnl_mean": e.pnl_mean,
                "drawdown": e.drawdown,
                "hit_rate": e.hit_rate,
                "policy_breach": e.policy_breach,
                "data_quality": e.data_quality,
                "repeated_monitor_alerts": e.repeated_monitor_alerts,
            }
        )

        if d.next_state.startswith("RESEARCH_") or d.next_state == "QUARANTINED":
            research_rows.append(
                {
                    "ts_utc": ts,
                    "strategy_id": d.strategy_id,
                    "state": d.next_state,
                    "route": d.route,
                    "priority": d.priority,
                    "ticket_required": d.ticket_required,
                    "reason_codes": "|".join(d.reason_codes),
                    "status": "queued",
                }
            )

        if d.next_state == "QUARANTINED":
            quarantine_rows.append(
                {
                    "ts_utc": ts,
                    "strategy_id": d.strategy_id,
                    "from_state": d.prior_state,
                    "reason_codes": "|".join(d.reason_codes),
                    "containment": "strategy_paused",
                    "requires_manual_signoff": "true",
                }
            )

        dashboard_rows.append(
            {
                "strategy_id": d.strategy_id,
                "prior_state": d.prior_state,
                "next_state": d.next_state,
                "promoted_flag": str(d.action == "promote").lower(),
                "demoted_flag": str(d.action == "demote").lower(),
                "quarantined_flag": str(d.action == "quarantine").lower(),
                "research_only_flag": str(d.next_state.startswith("RESEARCH_") or d.next_state == "QUARANTINED").lower(),
                "routing_queue": d.route,
            }
        )

    _write_csv(
        run_dir / "lifecycle_transitions.csv",
        transition_rows,
        [
            "ts_utc",
            "strategy_id",
            "prior_state",
            "next_state",
            "action",
            "reason_codes",
            "sample_size",
            "pnl_mean",
            "drawdown",
            "hit_rate",
            "policy_breach",
            "data_quality",
            "repeated_monitor_alerts",
        ],
    )

    with (run_dir / "lifecycle_audit.jsonl").open("w", encoding="utf-8") as f:
        for row in transition_rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")

    _write_json(
        run_dir / "lifecycle_summary.json",
        {
            "generated_at": ts,
            "run_label": run_label,
            "transition_count": len(transition_rows),
            "promote_count": sum(1 for d in decisions if d.action == "promote"),
            "demote_count": sum(1 for d in decisions if d.action == "demote"),
            "quarantine_count": sum(1 for d in decisions if d.action == "quarantine"),
            "research_queue_count": len(research_rows),
        },
    )

    if emit_root_artifacts:
        _write_md(
            repo_root / "PHASE21_LIFECYCLE_POLICY.md",
            [
                "# PHASE21_LIFECYCLE_POLICY",
                "",
                "## Required Lifecycle States",
                "- OPERABLE",
                "- WATCH",
                "- REVISE",
                "- QUARANTINED",
                "- RETIRED",
                "- RESEARCH_FIX_HERE",
                "- RESEARCH_TRY_ELSEWHERE",
                "- RESEARCH_TRY_SOMETHING_NEW",
                "",
                "## Safety and Claim Boundary",
                "- Governance-state automation only; no live trading actions.",
                "- Quarantine is fail-safe and blocks strategy output until remediation routing.",
                "- This policy does not claim production profitability.",
            ],
        )

        _write_md(
            repo_root / "PHASE21_STRATEGY_STATE_MACHINE.md",
            [
                "# PHASE21_STRATEGY_STATE_MACHINE",
                "",
                "```text",
                "REVISE -> OPERABLE (promotion)",
                "OPERABLE -> WATCH (demotion)",
                "WATCH -> REVISE (revision path)",
                "OPERABLE|WATCH|REVISE -> QUARANTINED (safety breach)",
                "WATCH -> RETIRED (persistent repeated failure)",
                "QUARANTINED -> RESEARCH_FIX_HERE | RESEARCH_TRY_ELSEWHERE | RESEARCH_TRY_SOMETHING_NEW",
                "RESEARCH_* -> REVISE (when remediation_complete=true)",
                "```",
            ],
        )

        _write_csv(
            repo_root / "PHASE21_TRANSITION_RULES.csv",
            TRANSITION_RULES,
            ["rule_id", "from_state", "to_state", "condition", "action", "audit_reason_code"],
        )

        _write_md(
            repo_root / "PHASE21_RESEARCH_ROUTING_RULES.md",
            [
                "# PHASE21_RESEARCH_ROUTING_RULES",
                "",
                "| priority | when | route | required_artifacts |",
                "|---|---|---|---|",
                *[
                    f"| {r['priority']} | {r['when']} | {r['route']} | {r['required_artifacts']} |"
                    for r in RESEARCH_ROUTING_RULES
                ],
            ],
        )

        _write_md(
            repo_root / "PHASE21_PROMOTION_DEMOTION_AUDIT.md",
            [
                "# PHASE21_PROMOTION_DEMOTION_AUDIT",
                "",
                f"- generated_at_utc: {ts}",
                f"- run_label: {run_label}",
                f"- transition_count: {len(transition_rows)}",
                f"- promote_count: {sum(1 for d in decisions if d.action == 'promote')}",
                f"- demote_count: {sum(1 for d in decisions if d.action == 'demote')}",
                f"- quarantine_count: {sum(1 for d in decisions if d.action == 'quarantine')}",
                "",
                "## Evidence",
                "- runs/phase21_lifecycle/<run_label>/lifecycle_transitions.csv",
                "- runs/phase21_lifecycle/<run_label>/lifecycle_audit.jsonl",
                "",
                "## No Overclaiming",
                "- This is deterministic governance routing evidence, not live-performance evidence.",
            ],
        )

        _write_csv(
            repo_root / "PHASE21_QUARANTINE_LOG.csv",
            quarantine_rows,
            ["ts_utc", "strategy_id", "from_state", "reason_codes", "containment", "requires_manual_signoff"],
        )

        _write_csv(
            repo_root / "PHASE21_RESEARCH_QUEUE_STATE.csv",
            research_rows,
            ["ts_utc", "strategy_id", "state", "route", "priority", "ticket_required", "reason_codes", "status"],
        )

        _write_csv(
            repo_root / "PHASE21_DASHBOARD_LIFECYCLE_MAPPING.csv",
            dashboard_rows,
            [
                "strategy_id",
                "prior_state",
                "next_state",
                "promoted_flag",
                "demoted_flag",
                "quarantined_flag",
                "research_only_flag",
                "routing_queue",
            ],
        )

        _write_md(
            repo_root / "PHASE21_DELEGATION_LEDGER.md",
            [
                "# PHASE21_DELEGATION_LEDGER",
                "",
                f"- generated_at_utc: {ts}",
                f"- run_label: {run_label}",
                "",
                "| strategy_id | transition_action | delegated_to | priority | required_artifacts |",
                "|---|---|---|---|---|",
                *(
                    [
                        f"| {r['strategy_id']} | research_route | {r['route']} | {r['priority']} | transition packet + remediation evidence |"
                        for r in research_rows
                    ]
                    if research_rows
                    else ["| (none) | retain | (none) | (none) | (none) |"]
                ),
            ],
        )

        produced_paths = [
            repo_root / "PHASE21_LIFECYCLE_POLICY.md",
            repo_root / "PHASE21_STRATEGY_STATE_MACHINE.md",
            repo_root / "PHASE21_TRANSITION_RULES.csv",
            repo_root / "PHASE21_RESEARCH_ROUTING_RULES.md",
            repo_root / "PHASE21_PROMOTION_DEMOTION_AUDIT.md",
            repo_root / "PHASE21_QUARANTINE_LOG.csv",
            repo_root / "PHASE21_RESEARCH_QUEUE_STATE.csv",
            repo_root / "PHASE21_DASHBOARD_LIFECYCLE_MAPPING.csv",
            repo_root / "PHASE21_DELEGATION_LEDGER.md",
            run_dir / "lifecycle_transitions.csv",
            run_dir / "lifecycle_audit.jsonl",
        ]

        proof_lines = [
            "# PHASE21_AUTOMATION_EXECUTION_PROOF",
            "",
            f"- generated_at_utc: {ts}",
            f"- run_label: {run_label}",
            "- execution_mode: offline_fixture_demo",
            "- live_trading_actions: none",
            "",
            "## Produced Artifacts (sha256)",
            *[f"- `{p.relative_to(repo_root)}`: `{_sha256(p)}`" for p in produced_paths],
        ]
        _write_md(repo_root / "PHASE21_AUTOMATION_EXECUTION_PROOF.md", proof_lines)

    return {
        "generated_at": ts,
        "run_label": run_label,
        "run_dir": str(run_dir),
        "transition_count": len(transition_rows),
        "promote_count": sum(1 for d in decisions if d.action == "promote"),
        "demote_count": sum(1 for d in decisions if d.action == "demote"),
        "quarantine_count": sum(1 for d in decisions if d.action == "quarantine"),
        "research_queue_count": len(research_rows),
        "strategies": [d.strategy_id for d in decisions],
    }
