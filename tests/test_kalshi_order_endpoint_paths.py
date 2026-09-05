from __future__ import annotations

import unittest
from unittest import mock

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient
from src.prism_director.alpha_rebuild.write_boundary import LegacyWriteSurfaceRetired


class TestKalshiOrderEndpointPaths(unittest.TestCase):
    def test_cancel_is_retired_before_any_http_path_is_constructed(self) -> None:
        c = KalshiRestClient(base_url="https://demo-api.kalshi.co/trade-api/v2", require_auth=False)
        with mock.patch.object(c, "_request_json", return_value={"ok": True}) as m:
            with self.assertRaises(LegacyWriteSurfaceRetired):
                c.cancel_order("abc-123")
        m.assert_not_called()

    def test_decrease_is_retired_before_any_http_path_is_constructed(self) -> None:
        c = KalshiRestClient(base_url="https://demo-api.kalshi.co/trade-api/v2", require_auth=False)
        with mock.patch.object(c, "_request_json", return_value={"ok": True}) as m:
            with self.assertRaises(LegacyWriteSurfaceRetired):
                c.decrease_order("abc-123", 2)
        m.assert_not_called()


if __name__ == "__main__":
    unittest.main()
