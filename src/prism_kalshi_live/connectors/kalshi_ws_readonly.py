"""Minimal authenticated, read-only Kalshi WebSocket probe.

The alpha rebuild needs to verify the current WebSocket handshake and public
orderbook subscription without reviving any order-placement surface.  This
module uses only the Python standard library, accepts only official Kalshi WSS
hosts, and sends exactly one ephemeral ``subscribe`` command.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import ssl
import struct
import time
import urllib.parse
from datetime import datetime, timezone
from typing import Any, Mapping

from .kalshi_rest import _auth_headers_from_env


WS_PATH = "/trade-api/ws/v2"
TRUSTED_KALSHI_WS_HOSTS = frozenset(
    {
        "external-api-ws.kalshi.com",
        "api.elections.kalshi.com",
        "external-api-ws.demo.kalshi.co",
        "demo-api.kalshi.co",
    }
)
_WEBSOCKET_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
_MAX_HANDSHAKE_BYTES = 64 * 1024
_MAX_FRAME_BYTES = 4 * 1024 * 1024


class KalshiReadOnlyWebSocketError(RuntimeError):
    """Raised when the bounded read-only WebSocket probe cannot complete."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def websocket_url_for_rest_base(rest_base_url: str) -> str:
    """Return the official dedicated WSS URL for a known REST environment."""

    parsed = urllib.parse.urlparse(rest_base_url)
    host = (parsed.hostname or "").lower()
    if host in {"external-api.demo.kalshi.co", "demo-api.kalshi.co"}:
        return f"wss://external-api-ws.demo.kalshi.co{WS_PATH}"
    if host in {"external-api.kalshi.com", "api.elections.kalshi.com"}:
        return f"wss://external-api-ws.kalshi.com{WS_PATH}"
    raise KalshiReadOnlyWebSocketError("Cannot derive a Kalshi WebSocket URL from an untrusted REST host")


def _validate_ws_url(ws_url: str) -> urllib.parse.ParseResult:
    parsed = urllib.parse.urlparse(ws_url)
    if (
        parsed.scheme != "wss"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.query
        or parsed.fragment
    ):
        raise KalshiReadOnlyWebSocketError("Kalshi WebSocket URL must be a credential-free wss:// URL")
    if parsed.hostname.lower() not in TRUSTED_KALSHI_WS_HOSTS:
        raise KalshiReadOnlyWebSocketError("Refusing to send Kalshi authentication headers to an untrusted WSS host")
    if parsed.path.rstrip("/") != WS_PATH:
        raise KalshiReadOnlyWebSocketError(f"Kalshi WebSocket URL must use {WS_PATH}")
    return parsed


class _BufferedSocket:
    def __init__(self, sock: ssl.SSLSocket, initial: bytes = b"") -> None:
        self.sock = sock
        self.buffer = bytearray(initial)

    def read_exact(self, size: int) -> bytes:
        while len(self.buffer) < size:
            chunk = self.sock.recv(max(4096, size - len(self.buffer)))
            if not chunk:
                raise KalshiReadOnlyWebSocketError("WebSocket peer closed the connection")
            self.buffer.extend(chunk)
        result = bytes(self.buffer[:size])
        del self.buffer[:size]
        return result


def _mask_payload(payload: bytes, mask: bytes) -> bytes:
    return bytes(value ^ mask[index % 4] for index, value in enumerate(payload))


def _send_client_frame(sock: ssl.SSLSocket, opcode: int, payload: bytes = b"") -> None:
    if len(payload) > _MAX_FRAME_BYTES:
        raise KalshiReadOnlyWebSocketError("Outbound WebSocket frame exceeds the probe safety limit")
    first = 0x80 | (opcode & 0x0F)
    length = len(payload)
    if length < 126:
        header = bytes((first, 0x80 | length))
    elif length <= 0xFFFF:
        header = bytes((first, 0x80 | 126)) + struct.pack("!H", length)
    else:
        header = bytes((first, 0x80 | 127)) + struct.pack("!Q", length)
    mask = os.urandom(4)
    sock.sendall(header + mask + _mask_payload(payload, mask))


def _receive_frame(reader: _BufferedSocket) -> tuple[int, bytes]:
    first, second = reader.read_exact(2)
    fin = bool(first & 0x80)
    reserved = first & 0x70
    opcode = first & 0x0F
    masked = bool(second & 0x80)
    length = second & 0x7F
    if reserved:
        raise KalshiReadOnlyWebSocketError("Unexpected WebSocket extension bits")
    if not fin:
        raise KalshiReadOnlyWebSocketError("Fragmented WebSocket messages are outside the bounded probe contract")
    if length == 126:
        length = struct.unpack("!H", reader.read_exact(2))[0]
    elif length == 127:
        length = struct.unpack("!Q", reader.read_exact(8))[0]
    if length > _MAX_FRAME_BYTES:
        raise KalshiReadOnlyWebSocketError("Inbound WebSocket frame exceeds the probe safety limit")
    mask = reader.read_exact(4) if masked else b""
    payload = reader.read_exact(length)
    if masked:
        payload = _mask_payload(payload, mask)
    return opcode, payload


def _open_authenticated_socket(ws_url: str, *, timeout_s: float) -> tuple[ssl.SSLSocket, _BufferedSocket, Mapping[str, str]]:
    parsed = _validate_ws_url(ws_url)
    host = str(parsed.hostname)
    port = parsed.port or 443
    path = parsed.path
    auth_headers = _auth_headers_from_env(require=True, method="GET", path_without_query=path)
    websocket_key = base64.b64encode(os.urandom(16)).decode("ascii")
    host_header = host if port == 443 else f"{host}:{port}"
    request_lines = [
        f"GET {path} HTTP/1.1",
        f"Host: {host_header}",
        "Upgrade: websocket",
        "Connection: Upgrade",
        f"Sec-WebSocket-Key: {websocket_key}",
        "Sec-WebSocket-Version: 13",
        "User-Agent: PRISM-alpha-rebuild-readonly/1",
    ]
    request_lines.extend(f"{name}: {value}" for name, value in auth_headers.items())
    request = ("\r\n".join(request_lines) + "\r\n\r\n").encode("ascii")

    raw_sock = socket.create_connection((host, port), timeout=timeout_s)
    try:
        tls_sock = ssl.create_default_context().wrap_socket(raw_sock, server_hostname=host)
    except Exception:
        raw_sock.close()
        raise
    tls_sock.settimeout(timeout_s)
    tls_sock.sendall(request)

    response = bytearray()
    while b"\r\n\r\n" not in response:
        chunk = tls_sock.recv(4096)
        if not chunk:
            tls_sock.close()
            raise KalshiReadOnlyWebSocketError("WebSocket peer closed during HTTP upgrade")
        response.extend(chunk)
        if len(response) > _MAX_HANDSHAKE_BYTES:
            tls_sock.close()
            raise KalshiReadOnlyWebSocketError("WebSocket HTTP upgrade response exceeded the safety limit")
    header_blob, initial = bytes(response).split(b"\r\n\r\n", 1)
    lines = header_blob.decode("iso-8859-1").split("\r\n")
    if not lines or " 101 " not in f" {lines[0]} ":
        tls_sock.close()
        status = lines[0] if lines else "missing status line"
        raise KalshiReadOnlyWebSocketError(f"WebSocket HTTP upgrade failed: {status}")
    response_headers: dict[str, str] = {}
    for line in lines[1:]:
        if ":" in line:
            name, value = line.split(":", 1)
            response_headers[name.strip().lower()] = value.strip()
    expected_accept = base64.b64encode(hashlib.sha1((websocket_key + _WEBSOCKET_GUID).encode("ascii")).digest()).decode(
        "ascii"
    )
    if response_headers.get("sec-websocket-accept") != expected_accept:
        tls_sock.close()
        raise KalshiReadOnlyWebSocketError("WebSocket server returned an invalid Sec-WebSocket-Accept value")
    return tls_sock, _BufferedSocket(tls_sock, initial), response_headers


def probe_orderbook_subscription(
    *, market_ticker: str, ws_url: str, timeout_s: float = 10.0, max_messages: int = 12
) -> dict[str, Any]:
    """Authenticate, subscribe to one public orderbook, and capture a snapshot.

    The only application message sent is a ``subscribe`` command for the
    documented ``orderbook_delta`` channel.  No user-order/fill channel and no
    venue mutation is accessed.
    """

    if not market_ticker or any(ord(character) < 32 for character in market_ticker):
        raise KalshiReadOnlyWebSocketError("market_ticker must be a non-empty printable string")
    _validate_ws_url(ws_url)
    started_at = _utc_now()
    started_clock = time.monotonic()
    sock: ssl.SSLSocket | None = None
    messages: list[dict[str, Any]] = []
    subscribed = False
    snapshot = False
    try:
        sock, reader, response_headers = _open_authenticated_socket(ws_url, timeout_s=timeout_s)
        subscription = {
            "id": 1,
            "cmd": "subscribe",
            "params": {"channels": ["orderbook_delta"], "market_tickers": [market_ticker]},
        }
        _send_client_frame(sock, 0x1, json.dumps(subscription, separators=(",", ":")).encode("utf-8"))
        deadline = time.monotonic() + timeout_s
        while len(messages) < max_messages and time.monotonic() < deadline:
            sock.settimeout(max(0.1, deadline - time.monotonic()))
            opcode, payload = _receive_frame(reader)
            if opcode == 0x8:
                break
            if opcode == 0x9:
                _send_client_frame(sock, 0xA, payload)
                continue
            if opcode == 0xA:
                continue
            if opcode != 0x1:
                raise KalshiReadOnlyWebSocketError(f"Unexpected WebSocket opcode: {opcode}")
            arrival_ts = _utc_now()
            try:
                decoded = json.loads(payload.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise KalshiReadOnlyWebSocketError("WebSocket text frame was not valid JSON") from exc
            if not isinstance(decoded, Mapping):
                raise KalshiReadOnlyWebSocketError("WebSocket JSON message was not an object")
            message_type = str(decoded.get("type", ""))
            messages.append(
                {
                    "arrival_ts": arrival_ts,
                    "raw_text_sha256": hashlib.sha256(payload).hexdigest(),
                    "payload": dict(decoded),
                }
            )
            if message_type == "error":
                error_message = decoded.get("msg")
                raise KalshiReadOnlyWebSocketError(f"Kalshi WebSocket subscription error: {error_message}")
            subscribed = subscribed or message_type == "subscribed"
            snapshot = snapshot or message_type == "orderbook_snapshot"
            if subscribed and snapshot:
                break
        return {
            "artifact_type": "KALSHI_V2_READONLY_WEBSOCKET_CAPTURE",
            "started_at": started_at,
            "completed_at": _utc_now(),
            "elapsed_ms": round((time.monotonic() - started_clock) * 1000, 3),
            "ws_url": ws_url,
            "signed_path": WS_PATH,
            "outbound_application_commands": ["subscribe"],
            "channel": "orderbook_delta",
            "market_ticker_sha256": hashlib.sha256(market_ticker.encode("utf-8")).hexdigest(),
            "tls_version": sock.version(),
            "cipher": sock.cipher()[0] if sock.cipher() else None,
            "upgrade_headers": sorted(response_headers),
            "subscription_confirmed": subscribed,
            "snapshot_received": snapshot,
            "message_types": [str(item["payload"].get("type", "")) for item in messages],
            "messages": messages,
        }
    except (TimeoutError, socket.timeout) as exc:
        raise KalshiReadOnlyWebSocketError("Timed out waiting for Kalshi WebSocket subscription evidence") from exc
    finally:
        if sock is not None:
            try:
                _send_client_frame(sock, 0x8, struct.pack("!H", 1000))
            except Exception:
                pass
            sock.close()
