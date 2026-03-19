from __future__ import annotations

import os
import tempfile
import unittest
from unittest import mock

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from src.prism_kalshi_live.connectors import kalshi_rest


class TestKalshiDemoAuthSigning(unittest.TestCase):
    def setUp(self) -> None:
        self._env = os.environ.copy()

    def tearDown(self) -> None:
        os.environ.clear()
        os.environ.update(self._env)

    def _write_temp_key(self) -> str:
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        pem = key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        )
        fd, path = tempfile.mkstemp(suffix=".pem")
        os.close(fd)
        with open(path, "wb") as f:
            f.write(pem)
        return path

    def test_signed_headers_present(self) -> None:
        key_path = self._write_temp_key()
        os.environ["KALSHI_ENV"] = "demo"
        os.environ["KALSHI_DEMO_API_KEY_ID"] = "demo-key-id"
        os.environ["KALSHI_DEMO_PRIVATE_KEY_PATH"] = key_path

        h = kalshi_rest._auth_headers_from_env(require=True, method="GET", path_without_query="/markets")
        self.assertIn("KALSHI-ACCESS-KEY", h)
        self.assertIn("KALSHI-ACCESS-TIMESTAMP", h)
        self.assertIn("KALSHI-ACCESS-SIGNATURE", h)

    def test_query_not_included_in_signed_path(self) -> None:
        key_path = self._write_temp_key()
        os.environ["KALSHI_ENV"] = "demo"
        os.environ["KALSHI_DEMO_API_KEY_ID"] = "demo-key-id"
        os.environ["KALSHI_DEMO_PRIVATE_KEY_PATH"] = key_path

        captured = {}

        def fake_auth(*, require=False, method="GET", path_without_query="/"):
            captured["method"] = method
            captured["path_without_query"] = path_without_query
            return {"KALSHI-ACCESS-KEY": "k", "KALSHI-ACCESS-TIMESTAMP": "1", "KALSHI-ACCESS-SIGNATURE": "s"}

        class FakeResp:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def read(self):
                return b"{}"

        client = kalshi_rest.KalshiRestClient(base_url="https://demo-api.kalshi.co/trade-api/v2", max_retries=0, require_auth=True)

        with mock.patch("src.prism_kalshi_live.connectors.kalshi_rest._auth_headers_from_env", side_effect=fake_auth):
            with mock.patch("urllib.request.urlopen", return_value=FakeResp()):
                client.list_markets({"path": "/markets", "status": "open", "limit": 5})

        self.assertEqual(captured["method"], "GET")
        self.assertEqual(captured["path_without_query"], "/trade-api/v2/markets")


if __name__ == "__main__":
    unittest.main()
