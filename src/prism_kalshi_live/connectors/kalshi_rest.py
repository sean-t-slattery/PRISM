"""Kalshi REST client.

Default posture is read-first and fail-closed. This module now supports
bounded write endpoints used by PRISM-driven demo validation harnesses.

Implementation notes:
- Uses stdlib urllib (no third-party deps)
- Retries with exponential backoff on 429/5xx
- Auth is loaded from env vars only (never committed)
- Returns normalized python dicts
"""

from __future__ import annotations

import base64
import json
import os
import subprocess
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
    # Default to Kalshi trade API v2 base.
    return os.environ.get("KALSHI_BASE_URL", "https://api.elections.kalshi.com/trade-api/v2")


def _signing_path(base_url: str, path: str) -> str:
    parsed = urllib.parse.urlparse(base_url)
    prefix = parsed.path.rstrip("/")
    if not path.startswith("/"):
        path = "/" + path
    return f"{prefix}{path}"


def _sign_request(private_key_path: str, message: str) -> str:
    if not os.path.isfile(private_key_path):
        raise KalshiRestError(f"KALSHI_PRIVATE_KEY_PATH does not exist: {private_key_path}")
    if not os.access(private_key_path, os.R_OK):
        raise KalshiRestError(f"KALSHI_PRIVATE_KEY_PATH is not readable: {private_key_path}")
    proc = subprocess.run(
        [
            "openssl",
            "dgst",
            "-sha256",
            "-sign",
            private_key_path,
            "-sigopt",
            "rsa_padding_mode:pss",
            "-sigopt",
            "rsa_pss_saltlen:digest",
        ],
        input=message.encode("utf-8"),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if proc.returncode != 0:
        raise KalshiRestError(f"openssl signing failed: {proc.stderr.decode('utf-8', errors='ignore')}")
    return base64.b64encode(proc.stdout).decode("ascii")


def _auth_headers_for_request(*, method: str, path: str, base_url: str, require: bool = False) -> Dict[str, str]:
    """Auth header mapping.

    Supported auth sources:
    - Bearer token via KALSHI_BEARER_TOKEN
    - Key id/secret via KALSHI_KEY_ID + KALSHI_KEY_SECRET
    - Key id + private key path via KALSHI_KEY_ID + KALSHI_PRIVATE_KEY_PATH (RSA-PSS)
    """

    key_id = os.environ.get("KALSHI_KEY_ID")
    key_secret = os.environ.get("KALSHI_KEY_SECRET")
    bearer = os.environ.get("KALSHI_BEARER_TOKEN")
    private_key_path = os.environ.get("KALSHI_PRIVATE_KEY_PATH")

    headers: Dict[str, str] = {}

    if bearer:
        headers["Authorization"] = f"Bearer {bearer}"

    if key_id and private_key_path:
        ts = str(int(time.time() * 1000))
        signing_msg = f"{ts}{method.upper()}{_signing_path(base_url, path)}"
        sig = _sign_request(private_key_path, signing_msg)
        headers["KALSHI-ACCESS-KEY"] = key_id
        headers["KALSHI-ACCESS-TIMESTAMP"] = ts
        headers["KALSHI-ACCESS-SIGNATURE"] = sig
    elif key_id and key_secret:
        headers["X-Kalshi-Key-Id"] = key_id
        headers["X-Kalshi-Key-Secret"] = key_secret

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
        _auth_headers_for_request(method="GET", path="/portfolio/balance", base_url=self.base_url, require=self.require_auth)

    def _request_json(
        self,
        path: str,
        params: Optional[Mapping[str, Any]] = None,
        *,
        method: str = "GET",
        body: Optional[Mapping[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not path.startswith("/"):
            path = "/" + path
        method_u = method.upper().strip()
        url = self.base_url.rstrip("/") + path
        if params:
            q = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            if q:
                url = url + "?" + q

        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            **_auth_headers_for_request(method=method_u, path=path, base_url=self.base_url, require=self.require_auth),
        }

        data_bytes = None
        if body is not None:
            data_bytes = json.dumps(body).encode("utf-8")

        debug = os.environ.get("KALSHI_DEBUG", "0") == "1"
        if debug:
            print(f"[kalshi_rest] method={method_u} path={path}")

        last_err: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(url=url, headers=headers, method=method_u, data=data_bytes)
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    raw = resp.read().decode("utf-8")
                    if debug:
                        print(f"[kalshi_rest] status=2xx bytes={len(raw)}")
                    return json.loads(raw) if raw else {}
            except urllib.error.HTTPError as e:
                last_err = e
                status = getattr(e, "code", None)
                body_txt = ""
                try:
                    body_txt = e.read().decode("utf-8", errors="ignore")
                except Exception:
                    body_txt = ""
                if debug:
                    print(f"[kalshi_rest] status={status} method={method_u} path={path} body={body_txt[:300]}")
                if status in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    time.sleep(self.backoff_s * (2**attempt))
                    continue
                raise KalshiRestError(f"HTTP error {status} for {method_u} {path} body={body_txt}") from e
            except Exception as e:
                last_err = e
                if attempt < self.max_retries:
                    time.sleep(self.backoff_s * (2**attempt))
                    continue
                raise KalshiRestError(f"Request failed for {method_u} {path}") from e

        raise KalshiRestError("Request failed") from last_err

    # --- Read endpoints ---
    def list_markets(self, filters: Mapping[str, Any]) -> Dict[str, Any]:
        path = str(filters.get("path", "/markets"))
        params = {k: v for k, v in filters.items() if k not in {"path"}}
        return self._request_json(path, params=params, method="GET")

    def discover_markets(self, filters: Mapping[str, Any]) -> "list[dict]":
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

    def get_market(self, ticker: str) -> Dict[str, Any]:
        raw = self.list_markets({"tickers": ticker, "limit": 1})
        markets = raw.get("markets") or []
        if not markets:
            raise KalshiRestError(f"Market not found for ticker={ticker}")
        m = markets[0]
        if not isinstance(m, dict):
            raise KalshiRestError(f"Invalid market payload for ticker={ticker}")
        return m

    def get_trades(self, *, market_id: str, since: Optional[float] = None, limit: int = 200) -> Dict[str, Any]:
        path = "/markets/trades"
        params = {"market_ticker": market_id, "since": since, "limit": limit}
        return self._request_json(path, params=params, method="GET")

    def get_orderbook(self, *, market_id: str) -> Dict[str, Any]:
        return self._request_json(f"/markets/{market_id}/orderbook", method="GET")

    def get_portfolio_balance(self) -> Dict[str, Any]:
        return self._request_json("/portfolio/balance", method="GET")

    def get_orders(self, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        return self._request_json("/portfolio/orders", params=params, method="GET")

    def get_order(self, order_id: str) -> Dict[str, Any]:
        return self._request_json(f"/portfolio/orders/{order_id}", method="GET")

    def get_fills(self, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        return self._request_json("/portfolio/fills", params=params, method="GET")

    def get_positions(self, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        return self._request_json("/portfolio/positions", params=params, method="GET")

    def get_user_data_timestamp(self) -> Dict[str, Any]:
        return self._request_json("/exchange/user_data_timestamp", method="GET")

    # --- Write endpoints (bounded execution harnesses) ---
    def create_order(self, payload: Mapping[str, Any]) -> Dict[str, Any]:
        require_artifact = os.environ.get("PRISM_REQUIRE_DECISION_ARTIFACT", "1") == "1"
        artifact_id = payload.get("decision_artifact_id")
        if require_artifact and not artifact_id:
            raise KalshiRestError("create_order blocked: missing decision_artifact_id")
        body = dict(payload)
        # artifact id is local control-plane metadata; do not send to venue API schema.
        body.pop("decision_artifact_id", None)
        return self._request_json("/portfolio/orders", method="POST", body=body)

    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        return self._request_json(f"/portfolio/orders/{order_id}", method="DELETE")

    def decrease_order(self, order_id: str, payload: Mapping[str, Any]) -> Dict[str, Any]:
        return self._request_json(f"/portfolio/orders/{order_id}/decrease", method="POST", body=payload)
