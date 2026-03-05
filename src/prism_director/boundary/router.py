"""Director-only router enforcing vertical isolation.

Hard rule: prism_kalshi and prism_research MUST NOT communicate directly.
The only permitted bridge is this router, which enforces:
- explicit (source_vertical, dest_vertical, message_type) allow-list
- schema validation
- payload size limits
- redaction rules

This module is intentionally small and dependency-free.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Mapping, MutableMapping, Optional, Set, Tuple

from .schemas import SchemaValidationError, validate_message


class RoutingPolicyError(PermissionError):
    pass


_REDACT_KEYS_RE = re.compile(r"(token|api[_-]?key|secret|cookie)", re.IGNORECASE)


def redact(obj: Any) -> Any:
    """Redact secrets recursively (defense-in-depth).

    If a key name looks like it contains a secret, the value is replaced with "[REDACTED]".
    """

    if isinstance(obj, dict):
        out: Dict[str, Any] = {}
        for k, v in obj.items():
            if _REDACT_KEYS_RE.search(str(k)):
                out[k] = "[REDACTED]"
            else:
                out[k] = redact(v)
        return out
    if isinstance(obj, list):
        return [redact(v) for v in obj]
    return obj


@dataclass(frozen=True)
class Route:
    source_vertical: str
    dest_vertical: str
    message_type: str


@dataclass
class RouterConfig:
    allowed_routes: Set[Route]
    max_payload_bytes: int = 256_000


class DirectorRouter:
    def __init__(self, config: RouterConfig):
        self._config = config

    def validate_and_route(
        self,
        *,
        source_vertical: str,
        dest_vertical: str,
        message_type: str,
        payload: Mapping[str, Any],
    ) -> Dict[str, Any]:
        route = Route(source_vertical=source_vertical, dest_vertical=dest_vertical, message_type=message_type)
        if route not in self._config.allowed_routes:
            raise RoutingPolicyError(f"Route not allowed: {route}")

        # Redact first to reduce risk even if validation fails later.
        redacted = redact(payload)

        # Payload size limit.
        try:
            size = len(json.dumps(redacted, sort_keys=True).encode("utf-8"))
        except Exception:
            raise SchemaValidationError("Payload is not JSON-serializable")
        if size > self._config.max_payload_bytes:
            raise SchemaValidationError(f"Payload too large: {size} bytes > {self._config.max_payload_bytes}")

        validated = validate_message(message_type, redacted)
        return validated
