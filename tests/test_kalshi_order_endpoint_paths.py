from __future__ import annotations

import unittest
from unittest import mock

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


class TestKalshiOrderEndpointPaths(unittest.TestCase):
    def test_cancel_uses_delete_order_path(self) -> None:
        c = KalshiRestClient(base_url="https://demo-api.kalshi.co/trade-api/v2", require_auth=False)
        with mock.patch.object(c, "_request_json", return_value={"ok": True}) as m:
            c.cancel_order("abc-123")
        m.assert_called_once_with("/portfolio/orders/abc-123", method="DELETE")

    def test_decrease_uses_post_decrease_path(self) -> None:
        c = KalshiRestClient(base_url="https://demo-api.kalshi.co/trade-api/v2", require_auth=False)
        with mock.patch.object(c, "_request_json", return_value={"ok": True}) as m:
            c.decrease_order("abc-123", 2)
        m.assert_called_once_with("/portfolio/orders/abc-123/decrease", method="POST", body={"reduce_by": 2})


if __name__ == "__main__":
    unittest.main()
