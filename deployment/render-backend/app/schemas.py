from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


RangeParam = Literal["day", "week", "full"]


class APIError(BaseModel):
    code: str
    message: str
    details: dict[str, Any] = Field(default_factory=dict)


class APIEnvelope(BaseModel):
    ok: bool = True
    data: Any


class ErrorEnvelope(BaseModel):
    ok: bool = False
    error: APIError


class HealthResponse(BaseModel):
    status: Literal["ok"]
    service: str
    version: str
    data_root: str
    canonical_files_present: bool
    missing_files: list[str] = Field(default_factory=list)


class PnLCumulativeFilters(BaseModel):
    strategy_id: Optional[str] = None
    market_id: Optional[str] = None
    range: Optional[str] = None
