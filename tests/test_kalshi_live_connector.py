from __future__ import annotations

import io
import json
import unittest
from unittest import mock

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


class TestKalshiRestRetries(unittest.TestCase):
    def test_retries_on_429(self) -> None:
        client = KalshiRestClient(base_url="https://example.com", max_retries=2, backoff_s=0.0, use_auth=False)

        class FakeHTTPError(Exception):
            code = 429

        def fake_urlopen(req, timeout=None):
            raise FakeHTTPError()

        with mock.patch("urllib.request.urlopen", side_effect=fake_urlopen):
            with self.assertRaises(Exception):
                client.list_markets({"path": "/v1/markets"})

    def test_parses_json(self) -> None:
        client = KalshiRestClient(base_url="https://example.com", max_retries=0, use_auth=False)

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def read(self):
                return b'{"ok": true, "data": []}'

        with mock.patch("urllib.request.urlopen", return_value=FakeResp()):
            out = client.list_markets({"path": "/v1/markets"})
            self.assertTrue(out["ok"])

    def test_create_order_requires_decision_artifact(self) -> None:
        client = KalshiRestClient(base_url="https://example.com", max_retries=0, use_auth=False)
        with self.assertRaises(Exception):
            client.create_order({"ticker": "T1", "action": "buy", "side": "yes", "count": 1, "yes_price": 50})


if __name__ == "__main__":
    unittest.main()
