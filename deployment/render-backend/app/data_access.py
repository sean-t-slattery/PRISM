from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Literal, Optional

RangeParam = Literal["day", "week", "full"]
VALID_RANGES = {"day", "week", "full"}


class DataAccessError(Exception):
    def __init__(self, code: str, message: str, details: Optional[dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}


@dataclass(frozen=True)
class CanonicalFiles:
    strategy_registry: str = "strategy_registry.json"
    strategy_summaries: str = "strategy_summaries.json"
    markets: str = "markets.json"
    pnl_cumulative: str = "pnl_cumulative.json"
    pnl_strategy: str = "pnl_strategy.json"
    strategy_pnl_matrix: str = "strategy_pnl_matrix.json"
    leakage_boundaries: str = "leakage_boundaries.json"
    context_bar_snapshot: str = "context_bar_snapshot.json"
    saved_views: str = "saved_views.json"
    pnl_attribution_waterfall: str = "pnl_attribution_waterfall.json"
    risk_metrics: str = "risk_metrics.json"
    leakage_counterfactual: str = "leakage_counterfactual.json"
    strategy_stability_timeseries: str = "strategy_stability_timeseries.json"
    parameter_surface_heatmap: str = "parameter_surface_heatmap.json"
    execution_realism_summary: str = "execution_realism_summary.json"
    capacity_concentration: str = "capacity_concentration.json"
    walkforward_oos_report: str = "walkforward_oos_report.json"
    playback_downsampled_index: str = "playback_downsampled_index.json"
    data_quality_monitor: str = "data_quality_monitor.json"
    pnl_modes: str = "pnl_modes.json"
    capital_allocator: str = "capital_allocator.json"
    execution_state_primitives: str = "execution_state_primitives.json"
    trade_outcome_reconciliation: str = "trade_outcome_reconciliation.json"
    orderbook_enrichment: str = "orderbook_enrichment.json"
    playback_layers: str = "playback_layers.json"
    pnl_linkage_validation: str = "pnl_linkage_validation.json"
    strategy_coverage_summary: str = "strategy_coverage_summary.json"
    failure_mode_attribution: str = "failure_mode_attribution.json"
    cohort_evaluation: str = "cohort_evaluation.json"
    provenance_health: str = "provenance_health.json"
    dashboard_completeness_status: str = "dashboard_completeness_status.json"


class DataAccess:
    def __init__(self, data_root: Path) -> None:
        self.data_root = data_root
        self.files = CanonicalFiles()

    def canonical_files(self) -> list[str]:
        return [
            self.files.strategy_registry,
            self.files.strategy_summaries,
            self.files.markets,
            self.files.pnl_cumulative,
            self.files.pnl_strategy,
            self.files.strategy_pnl_matrix,
            self.files.leakage_boundaries,
            self.files.context_bar_snapshot,
            self.files.saved_views,
            self.files.pnl_attribution_waterfall,
            self.files.risk_metrics,
            self.files.leakage_counterfactual,
            self.files.strategy_stability_timeseries,
            self.files.parameter_surface_heatmap,
            self.files.execution_realism_summary,
            self.files.capacity_concentration,
            self.files.walkforward_oos_report,
            self.files.playback_downsampled_index,
            self.files.data_quality_monitor,
            self.files.pnl_modes,
            self.files.capital_allocator,
            self.files.execution_state_primitives,
            self.files.trade_outcome_reconciliation,
            self.files.orderbook_enrichment,
            self.files.playback_layers,
            self.files.pnl_linkage_validation,
            self.files.strategy_coverage_summary,
            self.files.failure_mode_attribution,
            self.files.cohort_evaluation,
            self.files.provenance_health,
            self.files.dashboard_completeness_status,
        ]

    def missing_canonical_files(self) -> list[str]:
        return [name for name in self.canonical_files() if not (self.data_root / name).exists()]

    def _resolve_required_file(self, filename: str) -> Path:
        path = self.data_root / filename
        if not path.exists():
            raise DataAccessError(
                code="MISSING_CANONICAL_DATA",
                message="Required dashboard_overhaul ETL output is missing.",
                details={"required_file": filename, "data_root": str(self.data_root)},
            )
        return path

    def _read_json(self, filename: str) -> Any:
        path = self._resolve_required_file(filename)
        try:
            with path.open("r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as exc:
            raise DataAccessError(
                code="INVALID_JSON",
                message="Canonical ETL output is not valid JSON.",
                details={"file": filename, "error": str(exc)},
            ) from exc

    def get_strategy_registry(self) -> Any:
        return self._read_json(self.files.strategy_registry)

    def get_strategy_summaries(self) -> Any:
        return self._read_json(self.files.strategy_summaries)

    def get_markets(self) -> Any:
        return self._read_json(self.files.markets)

    def _validate_range(self, range_value: str) -> None:
        if range_value not in VALID_RANGES:
            raise DataAccessError(
                code="INVALID_RANGE",
                message="Invalid range. Use one of: day, week, full.",
                details={"range": range_value, "allowed": sorted(VALID_RANGES)},
            )

    def _read_market_range_file(self, market_id: str, suffix: str, range_value: str) -> Any:
        self._validate_range(range_value)
        filename = f"market_{market_id}_{suffix}_{range_value}.json"
        return self._read_json(filename)

    def get_market_playback(self, market_id: str, range_value: str) -> Any:
        return self._read_market_range_file(market_id, "playback", range_value)

    def get_market_orderbook(self, market_id: str, range_value: str) -> Any:
        return self._read_market_range_file(market_id, "orderbook", range_value)

    def get_market_trades(self, market_id: str) -> Any:
        return self._read_json(f"market_{market_id}_trades.json")

    def get_pnl_cumulative(
        self,
        strategy_id: Optional[str],
        market_id: Optional[str],
        range_value: Optional[str],
    ) -> Any:
        data = self._read_json(self.files.pnl_cumulative)
        if isinstance(data, list):
            items: Iterable[Any] = data
        else:
            items = data.get("items", []) if isinstance(data, dict) else []

        if range_value is not None:
            self._validate_range(range_value)

        filtered = []
        for row in items:
            if not isinstance(row, dict):
                continue
            if strategy_id is not None and str(row.get("strategy_id")) != strategy_id:
                continue
            if market_id is not None and str(row.get("market_id")) != market_id:
                continue
            if range_value is not None and str(row.get("range")) != range_value:
                continue
            filtered.append(dict(row))

        # If a subset filter is applied, recompute cumulative PnL so views remain internally consistent.
        if strategy_id is not None or market_id is not None:
            filtered.sort(key=lambda r: str(r.get("timestamp", "")))
            running = 0.0
            for r in filtered:
                point = float(r.get("realized_pnl", 0.0) or 0.0) + float(r.get("unrealized_pnl", 0.0) or 0.0)
                running += point
                r["cumulative_pnl"] = running

        return {"items": filtered, "count": len(filtered)}

    def get_pnl_strategy(self, strategy_id: str) -> Any:
        data = self._read_json(self.files.pnl_strategy)
        if isinstance(data, dict):
            if strategy_id in data:
                result = data[strategy_id]
                if isinstance(result, dict):
                    result.setdefault("strategy_id", strategy_id)
                    result.setdefault("items", [])
                    result.setdefault("count", len(result.get("items", [])))
                    result.setdefault("has_canonical_trades", len(result.get("items", [])) > 0)
                    if "status" not in result:
                        result["status"] = (
                            "HAS_DATA" if result.get("has_canonical_trades") else "NO_DATA_IN_CURRENT_CANONICAL_WINDOW"
                        )
                return result
            items = data.get("items")
            if isinstance(items, list):
                matches = [x for x in items if isinstance(x, dict) and str(x.get("strategy_id")) == strategy_id]
                return {
                    "strategy_id": strategy_id,
                    "items": matches,
                    "count": len(matches),
                    "has_canonical_trades": len(matches) > 0,
                    "status": "HAS_DATA" if matches else "NO_DATA_IN_CURRENT_CANONICAL_WINDOW",
                }
        return {
            "strategy_id": strategy_id,
            "items": [],
            "count": 0,
            "has_canonical_trades": False,
            "status": "NO_DATA_IN_CURRENT_CANONICAL_WINDOW",
        }

    def get_strategy_pnl_matrix(self) -> Any:
        return self._read_json(self.files.strategy_pnl_matrix)

    def get_leakage_boundaries(self, market_id: Optional[str]) -> Any:
        data = self._read_json(self.files.leakage_boundaries)
        if market_id is None:
            return data

        if isinstance(data, dict):
            if market_id in data:
                return data[market_id]
            items = data.get("items")
            if isinstance(items, list):
                matches = [x for x in items if isinstance(x, dict) and str(x.get("market_id")) == market_id]
                return {"items": matches, "count": len(matches)}

        if isinstance(data, list):
            matches = [x for x in data if isinstance(x, dict) and str(x.get("market_id")) == market_id]
            return {"items": matches, "count": len(matches)}

        return {"items": [], "count": 0}

    def get_context(self) -> Any:
        return self._read_json(self.files.context_bar_snapshot)

    def get_saved_views(self) -> Any:
        return self._read_json(self.files.saved_views)

    def get_analytics_attribution(self) -> Any:
        return self._read_json(self.files.pnl_attribution_waterfall)

    def get_analytics_risk(self) -> Any:
        return self._read_json(self.files.risk_metrics)

    def get_analytics_leakage_counterfactual(self) -> Any:
        return self._read_json(self.files.leakage_counterfactual)

    def get_analytics_stability(self) -> Any:
        return self._read_json(self.files.strategy_stability_timeseries)

    def get_analytics_parameter_heatmap(self) -> Any:
        return self._read_json(self.files.parameter_surface_heatmap)

    def get_analytics_execution_realism(self) -> Any:
        return self._read_json(self.files.execution_realism_summary)

    def get_analytics_capacity(self) -> Any:
        return self._read_json(self.files.capacity_concentration)

    def get_analytics_walkforward(self) -> Any:
        return self._read_json(self.files.walkforward_oos_report)

    def get_analytics_perf(self) -> Any:
        return self._read_json(self.files.playback_downsampled_index)

    def get_analytics_data_quality(self) -> Any:
        return self._read_json(self.files.data_quality_monitor)

    def get_pnl_modes(self) -> Any:
        return self._read_json(self.files.pnl_modes)

    def get_capital_allocator(self) -> Any:
        return self._read_json(self.files.capital_allocator)

    def get_execution_state_primitives(self) -> Any:
        return self._read_json(self.files.execution_state_primitives)

    def get_trade_outcome_reconciliation(self) -> Any:
        return self._read_json(self.files.trade_outcome_reconciliation)

    def get_orderbook_enrichment(self) -> Any:
        return self._read_json(self.files.orderbook_enrichment)

    def get_playback_layers(self) -> Any:
        return self._read_json(self.files.playback_layers)

    def get_pnl_linkage_validation(self) -> Any:
        return self._read_json(self.files.pnl_linkage_validation)

    def get_strategy_coverage_summary(self) -> Any:
        return self._read_json(self.files.strategy_coverage_summary)

    def get_failure_mode_attribution(self) -> Any:
        return self._read_json(self.files.failure_mode_attribution)

    def get_cohort_evaluation(self) -> Any:
        return self._read_json(self.files.cohort_evaluation)

    def get_provenance_health(self) -> Any:
        return self._read_json(self.files.provenance_health)

    def get_dashboard_completeness_status(self) -> Any:
        return self._read_json(self.files.dashboard_completeness_status)
