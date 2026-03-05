"""Kalshi REST client (read-only, mock-friendly).

Implementation notes:
- Uses stdlib urllib (no third-party deps)
- Retries with exponential backoff on 429/5xx
- Auth is loaded from env vars only (never committed)

This client returns normalized python dicts only.
"""

from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional


class KalshiRestError(RuntimeError):
    pass


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except Exception:
        return default


def _base_url() -> str:
    return os.environ.get("KALSHI_BASE_URL", "https://trading-api.kalshi.com")


def _auth_headers_from_env() -> Dict[str, str]:
    """Best-effort auth header mapping.

    Kalshi auth schemes vary; we keep PRISM-side aliases:
    - KALSHI_KEY_ID
    - KALSHI_KEY_SECRET

    This function does NOT log secrets.
    """

    key_id = os.environ.get("KALSHI_KEY_ID")
    key_secret = os.environ.get("KALSHI_KEY_SECRET")

    # NOTE: Placeholder: Kalshi's official auth may require signed JWT headers.
    # We keep a simple header form here and rely on callers to provide a gateway
    # token if their environment supports it.
    headers: Dict[str, str] = {}
    if key_id and key_secret:
        headers["X-PRISM-KALSHI-KEY-ID"] = key_id
        headers["X-PRISM-KALSHI-KEY-SECRET"] = key_secret
    return headers


@dataclass
class KalshiRestClient:
    base_url: str = ""
    timeout_s: float = 10.0
    max_retries: int = 4
    backoff_s: float = 0.5

    def __post_init__(self) -> None:
        if not self.base_url:
            self.base_url = _base_url().rstrip("/")
        self.timeout_s = _env_float("KALSHI_TIMEOUT_S", self.timeout_s)

    def _request_json(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        url = self.base_url + path
        if params:
            q = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            url = url + ("?" + q)

        headers = {
            "Accept": "application/json",
            **_auth_headers_from_env(),
        }

        last_err: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(url=url, headers=headers, method="GET")
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    body = resp.read().decode("utf-8")
                    return json.loads(body) if body else {}
            except urllib.error.HTTPError as e:
                last_err = e
                status = getattr(e, "code", None)
                if status in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    time.sleep(self.backoff_s * (2**attempt))
                    continue
                raise KalshiRestError(f"HTTP error {status} for {path}") from e
            except Exception as e:
                last_err = e
                if attempt < self.max_retries:
                    time.sleep(self.backoff_s * (2**attempt))
                    continue
                raise KalshiRestError(f"Request failed for {path}") from e

        raise KalshiRestError("Request failed") from last_err

    # Read-only endpoints (best-effort names; can be updated when API is pinned)
    def list_markets(self, filters: Mapping[str, Any]) -> Dict[str, Any]:
        # Common patterns are /v1/markets or /markets; keep this configurable.
        path = filters.get("path", "/v1/markets")
        params = {k: v for k, v in filters.items() if k not in {"path"}}
        return self._request_json(path, params=params)

    def get_trades(self, *, market_id: str, since: Optional[float] = None, limit: int = 200) -> Dict[str, Any]:
        path = f"/v1/markets/{market_id}/trades"
        params = {"since": since, "limit": limit}
        return self._request_json(path, params=params)

    def get_orderbook(self, *, market_id: str) -> Dict[str, Any]:
        path = f"/v1/markets/{market_id}/orderbook"
        return self._request_json(path, params=None)
