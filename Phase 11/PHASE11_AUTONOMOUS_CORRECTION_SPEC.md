# Phase 11 — Autonomous Correction Loop Spec

## Purpose

Implement an auditable governance loop that automatically:
1. detects underperforming strategies,
2. applies quarantine/demotion actions,
3. reranks the active pool,
4. routes remediation work to research,
5. emits correction memo and append-only logs.

## Paper-only context constraints

- Follow claim boundaries in `paper/prism/PRISM_CLAIM_BOUNDARIES.md`.
- No live-profitability claims.
- Treat outputs as research governance artifacts, not execution authority.

## Input contract

Primary input table:
- `runs/<run_id>/stage7_research/STRATEGY_COMPARISON_TABLES.csv`
- fallback: `runs/<run_id>/stage7/STRATEGY_COMPARISON_TABLES.csv`

Required columns:
- `strategy`, `n_trades`, `pnl_sum`, `pnl_mean`, `hit_rate`

## Detection policy

A strategy is flagged underperforming if any hold:
- `n_trades < min_trades_support`
- `pnl_mean < min_pnl_mean`
- `pnl_sum < 0`
- `hit_rate < min_hit_rate`
- computed `health_score < min_health_score`

Severity:
- `severe` if `pnl_sum <= severe_pnl_sum` OR `hit_rate < severe_hit_rate` OR (`pnl_mean < min_pnl_mean` with enough support)
- otherwise `moderate`

Actions:
- `severe` -> `quarantine`
- `moderate` -> `demote`
- no flags -> `retain`

## Outputs

Runtime artifacts under `runs/<run_id>/stage11/`:
- `PHASE11_POLICY_CONFIG.json`
- `UNDERPERFORMANCE_DETECTION.json`
- `CORRECTION_ACTIONS.csv`
- `CORRECTED_STRATEGY_RANKING.csv`
- `RESEARCH_ROUTING_QUEUE.json`
- `CORRECTION_LOG.jsonl`
- `CORRECTION_MEMO.md`
- `DELEGATION_LEDGER.md`
- `CODE_AUDIT.md`

## Determinism and auditability

- Rule-based (non-LLM) decisioning.
- Every action tied to explicit reasons and source metrics.
- Research queue enumerates required return artifacts for remediation.
