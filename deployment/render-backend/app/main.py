from __future__ import annotations

import os
from pathlib import Path

from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .data_access import DataAccess, DataAccessError
from .schemas import APIEnvelope, APIError, ErrorEnvelope, HealthResponse

SERVICE_NAME = "prism-dashboard-overhaul-backend"
SERVICE_VERSION = "0.1.0"
DATA_ROOT = Path(__file__).resolve().parents[3] / "dashboard_overhaul" / "data"

app = FastAPI(title=SERVICE_NAME, version=SERVICE_VERSION)
data_access = DataAccess(DATA_ROOT)

DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "https://prism-tan-pi.vercel.app",
]
allowed_origins_env = [x.strip() for x in os.getenv("ALLOWED_ORIGINS", "").split(",") if x.strip()]
allowed_origins = allowed_origins_env or DEFAULT_ALLOWED_ORIGINS
allowed_origin_regex = os.getenv("ALLOWED_ORIGIN_REGEX", r"https://.*\.vercel\.app")

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=allowed_origin_regex,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(DataAccessError)
async def data_access_exception_handler(_: Request, exc: DataAccessError) -> JSONResponse:
    status_code = 404 if exc.code in {"MISSING_CANONICAL_DATA", "NOT_FOUND"} else 400
    payload = ErrorEnvelope(error=APIError(code=exc.code, message=exc.message, details=exc.details))
    return JSONResponse(status_code=status_code, content=payload.model_dump())


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    missing = data_access.missing_canonical_files()
    return HealthResponse(
        status="ok",
        service=SERVICE_NAME,
        version=SERVICE_VERSION,
        data_root=str(DATA_ROOT),
        canonical_files_present=(len(missing) == 0),
        missing_files=missing,
    )


@app.get("/api/strategy-registry", response_model=APIEnvelope)
def strategy_registry() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_strategy_registry())


@app.get("/api/strategy-summaries", response_model=APIEnvelope)
def strategy_summaries() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_strategy_summaries())


@app.get("/api/markets", response_model=APIEnvelope)
def markets() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_markets())


@app.get("/api/market/{market_id}/playback", response_model=APIEnvelope)
def market_playback(market_id: str, range: str = Query("day")) -> APIEnvelope:  # noqa: A002
    return APIEnvelope(data=data_access.get_market_playback(market_id=market_id, range_value=range))


@app.get("/api/market/{market_id}/orderbook", response_model=APIEnvelope)
def market_orderbook(market_id: str, range: str = Query("day")) -> APIEnvelope:  # noqa: A002
    return APIEnvelope(data=data_access.get_market_orderbook(market_id=market_id, range_value=range))


@app.get("/api/market/{market_id}/trades", response_model=APIEnvelope)
def market_trades(market_id: str) -> APIEnvelope:
    return APIEnvelope(data=data_access.get_market_trades(market_id=market_id))


@app.get("/api/pnl/cumulative", response_model=APIEnvelope)
def pnl_cumulative(
    strategy_id: str | None = Query(default=None),
    market_id: str | None = Query(default=None),
    range: str | None = Query(default=None),  # noqa: A002
) -> APIEnvelope:
    return APIEnvelope(
        data=data_access.get_pnl_cumulative(
            strategy_id=strategy_id,
            market_id=market_id,
            range_value=range,
        )
    )


@app.get("/api/pnl/strategy/{strategy_id}", response_model=APIEnvelope)
def pnl_strategy(strategy_id: str) -> APIEnvelope:
    return APIEnvelope(data=data_access.get_pnl_strategy(strategy_id=strategy_id))


@app.get("/api/pnl/strategy-matrix", response_model=APIEnvelope)
def pnl_strategy_matrix() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_strategy_pnl_matrix())


@app.get("/api/leakage-boundaries", response_model=APIEnvelope)
def leakage_boundaries(market_id: str | None = Query(default=None)) -> APIEnvelope:
    return APIEnvelope(data=data_access.get_leakage_boundaries(market_id=market_id))


@app.get("/api/context", response_model=APIEnvelope)
def context_snapshot() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_context())


@app.get("/api/saved-views", response_model=APIEnvelope)
def saved_views() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_saved_views())


@app.get("/api/analytics/attribution", response_model=APIEnvelope)
def analytics_attribution() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_attribution())


@app.get("/api/analytics/risk", response_model=APIEnvelope)
def analytics_risk() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_risk())


@app.get("/api/analytics/leakage-counterfactual", response_model=APIEnvelope)
def analytics_leakage_counterfactual() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_leakage_counterfactual())


@app.get("/api/analytics/stability", response_model=APIEnvelope)
def analytics_stability() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_stability())


@app.get("/api/analytics/parameter-heatmap", response_model=APIEnvelope)
def analytics_parameter_heatmap() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_parameter_heatmap())


@app.get("/api/analytics/execution-realism", response_model=APIEnvelope)
def analytics_execution_realism() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_execution_realism())


@app.get("/api/analytics/capacity", response_model=APIEnvelope)
def analytics_capacity() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_capacity())


@app.get("/api/analytics/walkforward", response_model=APIEnvelope)
def analytics_walkforward() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_walkforward())


@app.get("/api/analytics/perf", response_model=APIEnvelope)
def analytics_perf() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_perf())


@app.get("/api/analytics/data-quality", response_model=APIEnvelope)
def analytics_data_quality() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_analytics_data_quality())


@app.get("/api/pnl/modes", response_model=APIEnvelope)
def pnl_modes() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_pnl_modes())


@app.get("/api/capital/allocator", response_model=APIEnvelope)
def capital_allocator() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_capital_allocator())


@app.get("/api/execution/state-primitives", response_model=APIEnvelope)
def execution_state_primitives() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_execution_state_primitives())


@app.get("/api/diagnostics/trade-outcomes", response_model=APIEnvelope)
def diagnostics_trade_outcomes() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_trade_outcome_reconciliation())


@app.get("/api/orderbook/enrichment", response_model=APIEnvelope)
def orderbook_enrichment() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_orderbook_enrichment())


@app.get("/api/playback/layers", response_model=APIEnvelope)
def playback_layers() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_playback_layers())


@app.get("/api/linkage/validation", response_model=APIEnvelope)
def linkage_validation() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_pnl_linkage_validation())


@app.get("/api/strategy/coverage-summary", response_model=APIEnvelope)
def strategy_coverage_summary() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_strategy_coverage_summary())


@app.get("/api/failure-modes", response_model=APIEnvelope)
def failure_modes() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_failure_mode_attribution())


@app.get("/api/cohorts/evaluation", response_model=APIEnvelope)
def cohorts_evaluation() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_cohort_evaluation())


@app.get("/api/provenance/health", response_model=APIEnvelope)
def provenance_health() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_provenance_health())


@app.get("/api/completeness/status", response_model=APIEnvelope)
def completeness_status() -> APIEnvelope:
    return APIEnvelope(data=data_access.get_dashboard_completeness_status())
