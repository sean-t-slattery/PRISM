from __future__ import annotations

import json
import socket
import unittest
from unittest import mock

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient, KalshiRestError, _validate_base_url
from src.prism_kalshi_live.connectors.kalshi_ws_readonly import (
    KalshiReadOnlyWebSocketError,
    _BufferedSocket,
    _receive_frame,
    _send_client_frame,
    _validate_ws_url,
    websocket_url_for_rest_base,
)


class TestKalshiRuntimeReadOnlyBoundaries(unittest.TestCase):
    def test_authenticated_rest_credentials_only_target_official_v2_hosts(self) -> None:
        _validate_base_url("https://external-api.demo.kalshi.co/trade-api/v2", authenticated=True)
        with self.assertRaises(KalshiRestError):
            _validate_base_url("https://example.invalid/trade-api/v2", authenticated=True)
        with self.assertRaises(KalshiRestError):
            _validate_base_url("http://external-api.demo.kalshi.co/trade-api/v2", authenticated=True)
        with self.assertRaises(KalshiRestError):
            _validate_base_url("https://external-api.demo.kalshi.co/not-v2", authenticated=True)

    def test_public_client_does_not_construct_auth_headers(self) -> None:
        client = KalshiRestClient(
            base_url="https://example.invalid/trade-api/v2",
            max_retries=0,
            use_auth=False,
        )

        class FakeResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def read(self):
                return b'{"markets": [], "cursor": ""}'

        with mock.patch(
            "src.prism_kalshi_live.connectors.kalshi_rest._auth_headers_from_env"
        ) as auth_headers:
            with mock.patch("urllib.request.urlopen", return_value=FakeResponse()):
                client.list_markets({"status": "open", "limit": 1})
        auth_headers.assert_not_called()

    def test_require_auth_cannot_be_combined_with_disabled_auth(self) -> None:
        with self.assertRaises(KalshiRestError):
            KalshiRestClient(
                base_url="https://external-api.demo.kalshi.co/trade-api/v2",
                require_auth=True,
                use_auth=False,
            )

    def test_rest_environment_maps_to_dedicated_websocket_host(self) -> None:
        self.assertEqual(
            websocket_url_for_rest_base("https://demo-api.kalshi.co/trade-api/v2"),
            "wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2",
        )
        self.assertEqual(
            websocket_url_for_rest_base("https://api.elections.kalshi.com/trade-api/v2"),
            "wss://external-api-ws.kalshi.com/trade-api/ws/v2",
        )
        with self.assertRaises(KalshiReadOnlyWebSocketError):
            websocket_url_for_rest_base("https://example.invalid/trade-api/v2")

    def test_websocket_destination_is_strictly_allowlisted(self) -> None:
        _validate_ws_url("wss://external-api-ws.demo.kalshi.co/trade-api/ws/v2")
        with self.assertRaises(KalshiReadOnlyWebSocketError):
            _validate_ws_url("ws://external-api-ws.demo.kalshi.co/trade-api/ws/v2")
        with self.assertRaises(KalshiReadOnlyWebSocketError):
            _validate_ws_url("wss://example.invalid/trade-api/ws/v2")
        with self.assertRaises(KalshiReadOnlyWebSocketError):
            _validate_ws_url("wss://external-api-ws.demo.kalshi.co/not-v2")

    def test_client_text_frames_are_masked_and_round_trip(self) -> None:
        sender, receiver = socket.socketpair()
        try:
            payload = json.dumps({"cmd": "subscribe"}).encode("utf-8")
            _send_client_frame(sender, 0x1, payload)
            opcode, decoded = _receive_frame(_BufferedSocket(receiver))
            self.assertEqual(opcode, 0x1)
            self.assertEqual(decoded, payload)
        finally:
            sender.close()
            receiver.close()


if __name__ == "__main__":
    unittest.main()
