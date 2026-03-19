#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _load_key(path: str):
    return serialization.load_pem_private_key(Path(path).read_bytes(), password=None)


def _sign(private_key, message: bytes, mode: str) -> str:
    if mode == "pss_digest":
        sig = private_key.sign(message, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.DIGEST_LENGTH), hashes.SHA256())
    elif mode == "pss_max":
        sig = private_key.sign(message, padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH), hashes.SHA256())
    elif mode == "pkcs1v15":
        sig = private_key.sign(message, padding.PKCS1v15(), hashes.SHA256())
    else:
        raise ValueError(mode)
    return base64.b64encode(sig).decode("ascii")


def _request(base: str, key_id: str, private_key, method: str, req_path: str, sign_path: str, ts_mode: str, sign_mode: str):
    ts = str(int(time.time()*1000)) if ts_mode == "ms" else str(int(time.time()))
    msg = f"{ts}{method}{sign_path}".encode("utf-8")
    sig = _sign(private_key, msg, sign_mode)

    url = base.rstrip("/") + req_path
    req = urllib.request.Request(url=url, method=method, headers={
        "Accept": "application/json",
        "KALSHI-ACCESS-KEY": key_id,
        "KALSHI-ACCESS-TIMESTAMP": ts,
        "KALSHI-ACCESS-SIGNATURE": sig,
    })
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8")
            return {"status": int(getattr(resp, "status", 200)), "body_preview": body[:200]}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore") if hasattr(e, "read") else ""
        return {"status": int(getattr(e, "code", 0)), "body_preview": body[:200]}
    except Exception as e:
        return {"status": -1, "error": str(e)}


def main() -> None:
    p = argparse.ArgumentParser(description="Diagnose Kalshi demo auth failure modes")
    p.add_argument("--run-id", default=f"kalshi-demo-auth-diagnose-{now_id()}")
    p.add_argument("--out-root", default="runs")
    args = p.parse_args()

    env = os.environ.get("KALSHI_ENV", "").strip().lower()
    if env != "demo":
        raise SystemExit("KALSHI_ENV must be demo")

    base = os.environ["KALSHI_DEMO_API_ROOT"].strip()
    key_id = os.environ["KALSHI_DEMO_API_KEY_ID"].strip()
    key_path = os.environ["KALSHI_DEMO_PRIVATE_KEY_PATH"].strip()
    private_key = _load_key(key_path)

    variants = [
        {"id": "v1_pss_digest_ms_path", "req_path": "/portfolio/balance", "sign_path": "/portfolio/balance", "ts_mode": "ms", "sign_mode": "pss_digest"},
        {"id": "v2_pss_max_ms_path", "req_path": "/portfolio/balance", "sign_path": "/portfolio/balance", "ts_mode": "ms", "sign_mode": "pss_max"},
        {"id": "v3_pss_max_ms_prefixed", "req_path": "/portfolio/balance", "sign_path": "/trade-api/v2/portfolio/balance", "ts_mode": "ms", "sign_mode": "pss_max"},
        {"id": "v4_pss_digest_ms_prefixed", "req_path": "/portfolio/balance", "sign_path": "/trade-api/v2/portfolio/balance", "ts_mode": "ms", "sign_mode": "pss_digest"},
        {"id": "v5_pkcs1_ms_path", "req_path": "/portfolio/balance", "sign_path": "/portfolio/balance", "ts_mode": "ms", "sign_mode": "pkcs1v15"},
        {"id": "v6_pss_max_s_path", "req_path": "/portfolio/balance", "sign_path": "/portfolio/balance", "ts_mode": "s", "sign_mode": "pss_max"},
    ]

    out = {"run_id": args.run_id, "base_url": base, "results": []}
    for v in variants:
        r = _request(base, key_id, private_key, "GET", v["req_path"], v["sign_path"], v["ts_mode"], v["sign_mode"])
        out["results"].append({**v, **r})

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_auth_diagnose"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "diagnose.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))

    if not any(int(x.get("status",0)) == 200 for x in out["results"]):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
