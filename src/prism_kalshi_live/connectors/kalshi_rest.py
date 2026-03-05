"""Mock-first Kalshi REST wrapper.

This module is a stub: it defines a narrow interface the director workflow can
use later. Do not add credentials here; load secrets from env/secret-store in any
real implementation.

Read-only only (no trading).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class KalshiRestClient:
    api_base: str = "https://api.elections.kalshi.com"  # placeholder

    def list_markets(self, *, series: Optional[str] = None) -> List[Dict[str, Any]]:
        # Mock-first: return empty list.
        return []
