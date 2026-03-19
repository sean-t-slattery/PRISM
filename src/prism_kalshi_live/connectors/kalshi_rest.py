"""Kalshi REST client (demo-safe, read-only by default).

Capabilities:
- Explicit demo/prod environment boundary selection.
- RSA-PSS request signing with required Kalshi headers.
- Signature payload format: timestamp_ms + HTTP_METHOD + path_without_query.
- Read-only helper endpoints for smoke checks.

Security constraints:
- Secrets are loaded from environment only.
- No secret values are logged.
- Signing path never includes query parameters in the signed message.
"""

from __future__ import annotations

import base64
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Tuple

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


class KalshiRestError(RuntimeError):
    pass


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except Exception:
        return default


def _kalshi_env() -> str:
    return str(os.environ.get("KALSHI_ENV", "prod")).strip().lower()


def _base_url() -> str:
    env = _kalshi_env()
    if env == "demo":
        return os.environ.get("KALSHI_DEMO_API_ROOT", "https://demo-api.kalshi.co/trade-api/v2")
    return os.environ.get("KALSHI_BASE_URL", "https://api.elections.kalshi.com/trade-api/v2")


def _signing_path(base_url: str, request_path: str) -> str:
    """Build path used for Kalshi signature payload (without query parameters).

    Kalshi signatures are evaluated against the HTTP path as sent, which includes
    any API prefix present in the base URL (e.g. `/trade-api/v2`).
    """
    base_path = urllib.parse.urlparse(base_url).path or ""
    base_path = base_path.rstrip("/")
    req_path = request_path if request_path.startswith("/") else f"/{request_path}"
    full = f"{base_path}{req_path}" if base_path else req_path
    return full or "/"


def _auth_material() -> Tuple[str, Path]:
    """Resolve key id + private key path with explicit demo/prod boundary."""
    env = _kalshi_env()
    if env == "demo":
        key_id = os.environ.get("KALSHI_DEMO_API_KEY_ID", "").strip()
        key_path = os.environ.get("KALSHI_DEMO_PRIVATE_KEY_PATH", "").strip()
    else:
        key_id = os.environ.get("KALSHI_KEY_ID", "").strip()
        key_path = os.environ.get("KALSHI_PRIVATE_KEY_PATH", "").strip()

    if not key_id:
        raise KalshiRestError(f"missing Kalshi key id for env={env}")
    if not key_path:
        raise KalshiRestError(f"missing Kalshi private key path for env={env}")

    p = Path(key_path)
    if not p.is_file():
        raise KalshiRestError(f"Kalshi private key path does not exist: {p}")
    if not os.access(p, os.R_OK):
        raise KalshiRestError(f"Kalshi private key path is unreadable: {p}")

    return key_id, p


def _load_private_key(path: Path):
    try:
        return serialization.load_pem_private_key(path.read_bytes(), password=None)
    except Exception as e:
        raise KalshiRestError(f"failed loading private key from {path}") from e


def _signed_headers(method: str, path_without_query: str) -> Dict[str, str]:
    key_id, key_path = _auth_material()
    private_key = _load_private_key(key_path)

    ts_ms = str(int(time.time() * 1000))
    msg = f"{ts_ms}{method.upper()}{path_without_query}".encode("utf-8")
    sig = private_key.sign(
        msg,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH),
        hashes.SHA256(),
    )
    sig_b64 = base64.b64encode(sig).decode("ascii")

    return {
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-TIMESTAMP": ts_ms,
        "KALSHI-ACCESS-SIGNATURE": sig_b64,
    }


def _auth_headers_from_env(*, require: bool = False, method: str = "GET", path_without_query: str = "/") -> Dict[str, str]:
    """Generate auth headers.

    Primary mode: signed headers via private key (demo/prod env aware).
    Optional fallback: bearer token, if explicitly configured.
    """

    headers: Dict[str, str] = {}

    bearer = os.environ.get("KALSHI_BEARER_TOKEN", "").strip()
    if bearer:
        headers["Authorization"] = f"Bearer {bearer}"

    # Private key signing mode (preferred and required in this pass)
    try:
        headers.update(_signed_headers(method=method, path_without_query=path_without_query))
    except Exception:
        if require:
            raise

    if require and not headers:
        raise KalshiRestError("missing Kalshi auth material")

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
        _auth_headers_from_env(
            require=self.require_auth,
            method="GET",
            path_without_query=_signing_path(self.base_url, "/portfolio/balance"),
        )

    def _request_json(
        self,
        path: str,
        params: Optional[Mapping[str, Any]] = None,
        method: str = "GET",
        body: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        if not path.startswith("/"):
            path = "/" + path

        url = self.base_url.rstrip("/") + path
        if params:
            q = urllib.parse.urlencode({k: v for k, v in params.items() if v is not None})
            url = url + ("?" + q)

        signing_path = _signing_path(self.base_url, path)
        headers = {
            "Accept": "application/json",
            "Content-Type": "application/json",
            **_auth_headers_from_env(require=self.require_auth, method=method, path_without_query=signing_path),
        }

        debug = os.environ.get("KALSHI_DEBUG", "0") == "1"
        if debug:
            # Safe diagnostics only.
            print(f"[kalshi_rest] env={_kalshi_env()} base_url={self.base_url}")
            print(f"[kalshi_rest] method={method} path={path}")

        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")

        last_err: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                req = urllib.request.Request(url=url, headers=headers, method=method, data=data)
                with urllib.request.urlopen(req, timeout=self.timeout_s) as resp:
                    payload = resp.read().decode("utf-8")
                    return json.loads(payload) if payload else {}
            except urllib.error.HTTPError as e:
                last_err = e
                status = getattr(e, "code", None)
                body_preview = ""
                try:
                    body_preview = e.read().decode("utf-8", errors="ignore")[:300]
                except Exception:
                    body_preview = ""
                if status in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    time.sleep(self.backoff_s * (2**attempt))
                    continue
                extra = f" body={body_preview}" if body_preview else ""
                raise KalshiRestError(f"HTTP error {status} for {method} {path}{extra}") from e
            except Exception as e:
                last_err = e
                if attempt < self.max_retries:
                    time.sleep(self.backoff_s * (2**attempt))
                    continue
                raise KalshiRestError(f"Request failed for {method} {path}") from e

        raise KalshiRestError("request failed") from last_err

    # ---- Read-only endpoints ----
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

    def get_trades(self, *, market_id: str, since: Optional[float] = None, limit: int = 200) -> Dict[str, Any]:
        return self._request_json("/markets/trades", params={"market_ticker": market_id, "since": since, "limit": limit}, method="GET")

    def get_orderbook(self, *, market_id: str) -> Dict[str, Any]:
        return self._request_json(f"/markets/{market_id}/orderbook", method="GET")

    def get_portfolio_balance(self) -> Dict[str, Any]:
        return self._request_json("/portfolio/balance", method="GET")

    # ---- Optional write-capable helpers (must be externally gated) ----
    def create_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._request_json("/portfolio/orders", method="POST", body=payload)

    def get_orders(self, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        return self._request_json("/portfolio/orders", method="GET", params=params or {})

    def get_order(self, order_id: str) -> Dict[str, Any]:
        return self._request_json(f"/portfolio/orders/{order_id}", method="GET")

    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        # Kalshi cancel contract: DELETE /portfolio/orders/{order_id}
        return self._request_json(f"/portfolio/orders/{order_id}", method="DELETE")

    def decrease_order(self, order_id: str, reduce_by: int) -> Dict[str, Any]:
        return self._request_json(f"/portfolio/orders/{order_id}/decrease", method="POST", body={"reduce_by": reduce_by})

    def get_fills(self, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        return self._request_json("/portfolio/fills", method="GET", params=params or {})

    def get_historical_orders(self, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        return self._request_json("/historical/orders", method="GET", params=params or {})

    def get_positions(self, params: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
        return self._request_json("/portfolio/positions", method="GET", params=params or {})
