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
    # Default to Kalshi trade API v2 base (read-only endpoints still apply).
    return os.environ.get("KALSHI_BASE_URL", "https://api.elections.kalshi.com/trade-api/v2")


def _auth_headers_from_env(*, require: bool = False) -> Dict[str, str]:
    """Auth header mapping.

    Supported auth sources:

    - If KALSHI_BEARER_TOKEN is set, pass Authorization: Bearer ...
    - If KALSHI_KEY_ID + KALSHI_KEY_SECRET are set, pass them as headers.
    - If KALSHI_KEY_ID + KALSHI_PRIVATE_KEY_PATH are set, treat that as valid
      file-based auth material for now. We do not perform full RSA signing yet;
      we only verify the file exists/readable and pass the key id header so the
      workflow can continue to the next stage.

    In live mode, set require=True to fail fast when nothing is provided.

    This function never logs secrets.
    """

    key_id = os.environ.get("KALSHI_KEY_ID")
    key_secret = os.environ.get("KALSHI_KEY_SECRET")
    bearer = os.environ.get("KALSHI_BEARER_TOKEN")
    private_key_path = os.environ.get("KALSHI_PRIVATE_KEY_PATH")

    headers: Dict[str, str] = {}

    if bearer:
        headers["Authorization"] = f"Bearer {bearer}"

    if key_id and key_secret:
        # Placeholder headers; replace with signed/JWT scheme once upstream is pinned.
        headers["X-Kalshi-Key-Id"] = key_id
        headers["X-Kalshi-Key-Secret"] = key_secret

    elif key_id and private_key_path:
        # File-based key path accepted as valid auth material for now.
        if not os.path.isfile(private_key_path):
            raise KalshiRestError(
                f"KALSHI_PRIVATE_KEY_PATH does not exist: {private_key_path}"
            )
        if not os.access(private_key_path, os.R_OK):
            raise KalshiRestError(
                f"KALSHI_PRIVATE_KEY_PATH is not readable: {private_key_path}"
            )

        headers["X-Kalshi-Key-Id"] = key_id
        headers["X-Kalshi-Auth-Mode"] = "private_key_path"

    if require and not headers:
        raise KalshiRestError(
            "Missing Kalshi credentials. Set KALSHI_BEARER_TOKEN or "
            "(KALSHI_KEY_ID and KALSHI_KEY_SECRET) or "
            "(KALSHI_KEY_ID and KALSHI_PRIVATE_KEY_PATH)."
        )

    return headers

@dataclass
class KalshiRestClient:
    base_url: str = ""
    timeout_s: float = 10.0
    max_retries: int = 4
    backoff_s: float = 0.5
    require_auth: bool = False

    def __post_init__(self) -> None:
        if not self.base_url:
            self.base_url = _base_url().rstrip("/")
        self.timeout_s = _env_float("KALSHI_TIMEOUT_S", self.timeout_s)

    def ensure_auth(self) -> None:
        _auth_headers_from_env(require=self.require_auth)

    def _request_json(self, path: str, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        # Join base_url and path safely.
        if not path.startswith("/"):
            path = "/" + path
        url = self.base_url.rstrip("/") + path
        if params:
            q = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            url = url + ("?" + q)

        headers = {
            "Accept": "application/json",
            **_auth_headers_from_env(require=self.require_auth),
        }

        debug = os.environ.get("KALSHI_DEBUG", "0") == "1"
        if debug:
            # Safe diagnostics: never print headers or secrets.
            print(f"[kalshi_rest] base_url={self.base_url}")
            print(f"[kalshi_rest] path={path}")

        last_err: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(url=url, headers=headers, method="GET")
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    body = resp.read().decode("utf-8")
                    if debug:
                        print(f"[kalshi_rest] status=2xx bytes={len(body)}")
                    return json.loads(body) if body else {}
            except urllib.error.HTTPError as e:
                last_err = e
                status = getattr(e, "code", None)
                if debug:
                    print(f"[kalshi_rest] status={status} (http_error)")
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
        """Raw market list endpoint call (dict).

        This is a thin wrapper around the Kalshi markets endpoint.
        """

        path = str(filters.get("path", "/markets"))
        params = {k: v for k, v in filters.items() if k not in {"path"}}
        return self._request_json(path, params=params)

    def discover_markets(self, filters: Mapping[str, Any]) -> "list[dict]":
        """Return normalized market dicts.

        Filters (best-effort, applied client-side if API doesn’t support them):
        - status="open"
        - min_liquidity
        - min_time_to_expiry_s
        - event_type_allowlist
        """

        raw = self.list_markets(filters)
        markets = raw.get("markets") or raw.get("data") or raw.get("results") or []

        status = filters.get("status")
        min_liq = filters.get("min_liquidity")
        min_tte = filters.get("min_time_to_expiry_s")
        allow_types = set(filters.get("event_type_allowlist") or [])
        now = time.time()

        out = []
        for m in markets:
            if not isinstance(m, dict):
                continue
            if status and m.get("status") and m.get("status") != status:
                continue

            # best-effort fields
            liq = m.get("liquidity") or m.get("liquidity_score")
            if min_liq is not None and isinstance(liq, (int, float)) and float(liq) < float(min_liq):
                continue

            exp = m.get("expiration_ts") or m.get("close_ts") or m.get("close_time")
            try:
                exp_f = float(exp) if exp is not None else None
            except Exception:
                exp_f = None
            if min_tte is not None and exp_f is not None:
                if (exp_f - now) < float(min_tte):
                    continue

            etype = m.get("event_type") or m.get("category")
            if allow_types and etype is not None and str(etype) not in allow_types:
                continue

            out.append(m)

        return out

    def get_trades(self, *, market_id: str, since: Optional[float] = None, limit: int = 200) -> Dict[str, Any]:
        """Fetch recent trades (read-only).

        Kalshi trade API v2 supports a list endpoint:
          GET /markets/trades?market_ticker=<ticker>

        Some deployments do not expose /markets/<ticker>/trades.
        """

        path = "/markets/trades"
        params = {"market_ticker": market_id, "since": since, "limit": limit}
        return self._request_json(path, params=params)

    def get_orderbook(self, *, market_id: str) -> Dict[str, Any]:
        path = f"/markets/{market_id}/orderbook"
        return self._request_json(path, params=None)
