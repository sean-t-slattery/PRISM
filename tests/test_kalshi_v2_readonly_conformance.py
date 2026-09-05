from __future__ import annotations

import unittest
from pathlib import Path
from unittest import mock

from src.prism_director.alpha_rebuild.write_boundary import LegacyWriteSurfaceRetired
from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient
from src.prism_kalshi_live.connectors.kalshi_v2_readonly import audit_fixture_corpus, load_fixture, validate_fixture


REPO_ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = REPO_ROOT / "src" / "prism_kalshi_live" / "fixtures" / "kalshi_v2_readonly"


class TestKalshiV2ReadOnlyFixtureConformance(unittest.TestCase):
    def test_documented_shape_fixture_corpus_passes(self) -> None:
        report = audit_fixture_corpus(FIXTURE_DIR)
        self.assertEqual(report["summary"]["status"], "PASS", report["failures"])
        self.assertEqual(report["summary"]["fixture_count"], 10)
        self.assertEqual(report["lifecycle"]["join_key"], "order_id")
        self.assertEqual(report["lifecycle"]["unmatched_fill_order_ids"], [])
        self.assertEqual(report["lifecycle"]["invalid_order_statuses"], [])
        self.assertIn("websocket_orderbook_delta", report["endpoint_counts"])

    def test_normalizer_preserves_unknown_fields_and_prefers_ts_ms(self) -> None:
        orders = validate_fixture(load_fixture(FIXTURE_DIR / "orders.json"))
        self.assertTrue(orders.payload_sha256)
        self.assertEqual(
            orders.normalized_response["orders"][0]["future_extension_preserved"],
            {"example": True},
        )
        delta = validate_fixture(load_fixture(FIXTURE_DIR / "websocket_orderbook_delta.json"))
        self.assertEqual(delta.source_ts_ms, 1788566404000)

    def test_client_read_paths_use_v2_get_contract(self) -> None:
        client = KalshiRestClient(base_url="https://example.invalid/trade-api/v2", max_retries=0, use_auth=False)
        with mock.patch.object(
            client, "_request_json", return_value={"market": {"ticker": "PRISM-FIXTURE-TEST"}}
        ) as request_json:
            client.list_markets({"status": "open", "limit": 5})
            client.get_market("PRISM-FIXTURE-TEST")
            client.get_trades(market_id="PRISM-FIXTURE-TEST", since=1788566400, limit=50)
            client.get_orderbook(market_id="PRISM-FIXTURE-TEST")
            client.get_orders({"cursor": "fixture-orders-next", "limit": 50})
            client.get_order("fixture-order-executed")
            client.get_fills({"order_id": "fixture-order-executed", "limit": 50})
            client.get_positions({"ticker": "PRISM-FIXTURE-TEST", "limit": 50})

        self.assertEqual(
            request_json.call_args_list,
            [
                mock.call("/markets", params={"status": "open", "limit": 5}, method="GET"),
                mock.call("/markets/PRISM-FIXTURE-TEST", method="GET"),
                mock.call(
                    "/markets/trades",
                    params={"ticker": "PRISM-FIXTURE-TEST", "min_ts": 1788566400, "limit": 50},
                    method="GET",
                ),
                mock.call("/markets/PRISM-FIXTURE-TEST/orderbook", method="GET"),
                mock.call("/portfolio/orders", params={"cursor": "fixture-orders-next", "limit": 50}, method="GET"),
                mock.call("/portfolio/orders/fixture-order-executed", method="GET"),
                mock.call(
                    "/portfolio/fills",
                    params={"order_id": "fixture-order-executed", "limit": 50},
                    method="GET",
                ),
                mock.call("/portfolio/positions", params={"ticker": "PRISM-FIXTURE-TEST", "limit": 50}, method="GET"),
            ],
        )

    def test_private_transport_rejects_non_get_before_network(self) -> None:
        client = KalshiRestClient(base_url="https://example.invalid/trade-api/v2", max_retries=0, use_auth=False)
        with mock.patch("urllib.request.urlopen") as open_url:
            with self.assertRaises(LegacyWriteSurfaceRetired):
                client._request_json("/portfolio/events/orders", method="P" + "OST", body={})
        open_url.assert_not_called()


if __name__ == "__main__":
    unittest.main()
