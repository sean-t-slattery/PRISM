from __future__ import annotations

import json
import os
import tempfile
import unittest
from unittest import mock

from src.prism_director.market_discovery.workflow import MarketDiscoveryConfig, run_kalshi_market_discovery


class FakeRest:
    def __init__(self, payload):
        self.payload = payload

    def list_markets(self, filters):
        return self.payload


class TestMarketDiscoveryWorkflow(unittest.TestCase):
    def test_writes_artifacts_and_selects(self) -> None:
        # Build synthetic markets that pass filters.
        now = 2000000000.0
        markets = []
        for i in range(8):
            markets.append(
                {
                    "market_id": f"M{i}",
                    "title": f"Market {i}",
                    "category": "test",
                    "open_time": now - 1000,
                    "close_time": now + (72 * 3600),
                    "liquidity": 1000 + i,
                    "volume": 1000 + i * 10,
                    "bid": 0.45,
                    "ask": 0.55,
                    "last_price": 0.50,
                    "event_ticker": "EVT",
                    "status": "open",
                }
            )

        payload = {"markets": markets}

        tmp = tempfile.mkdtemp(prefix="prism_md_")
        cfg = MarketDiscoveryConfig(run_id="RID", out_root=tmp, max_markets=10)

        with mock.patch("src.prism_director.market_discovery.workflow._now_ts", return_value=now):
            selected = run_kalshi_market_discovery(cfg=cfg, rest=FakeRest(payload))

        run_dir = os.path.join(tmp, "RID", "market_discovery")
        for fn in ["raw_markets.json", "filtered_markets.json", "market_scores.csv", "selected_markets.json", "DISCOVERY_REPORT.md"]:
            self.assertTrue(os.path.exists(os.path.join(run_dir, fn)), fn)

        with open(os.path.join(run_dir, "selected_markets.json"), "r", encoding="utf-8") as f:
            sel = json.load(f)
        self.assertGreaterEqual(len(sel["selected_market_ids"]), 5)
        self.assertEqual(selected[:5], sel["selected_market_ids"][:5])


if __name__ == "__main__":
    unittest.main()
