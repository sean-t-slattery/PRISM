from __future__ import annotations

import unittest

from src.prism_director.boundary.router import DirectorRouter, RoutingPolicyError
from src.prism_director.boundary.schemas import SchemaValidationError
from src.prism_director.workflows.registry import WORKFLOWS


class TestLiveKalshiWorkflowIsolation(unittest.TestCase):
    def setUp(self) -> None:
        self.wf = WORKFLOWS["LIVE_KALSHI_PRISM_TEST"]
        self.router: DirectorRouter = self.wf.router

    def test_isolation_blocks_disallowed_route(self) -> None:
        payload = {
            "run_id": "r1",
            "market_id": "M1",
            "ts_min": 0.0,
            "ts_max": 1.0,
            "events": [{"type": "trade", "size": 1.0}],
        }
        with self.assertRaises(RoutingPolicyError):
            self.router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="PRISM-research",
                message_type="MarketEventBatch",
                payload=payload,
            )

    def test_schema_validation_rejects_malformed_evidence_update(self) -> None:
        bad = {
            "run_id": "r1",
            "market_id": "M1",
            "t": 1.0,
            "y_eff": 2.0,
            "n_eff": 1.0,
            "feature_summary": {},
        }
        with self.assertRaises(SchemaValidationError):
            self.router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="EvidenceUpdate",
                payload=bad,
            )

    def test_redaction_strips_api_key_like_fields(self) -> None:
        payload = {
            "run_id": "r1",
            "market_id": "M1",
            "t": 1.0,
            "y_eff": 1.0,
            "n_eff": 1.0,
            "feature_summary": {"api_key": "SHOULD_NOT_PERSIST"},
        }
        validated = self.router.validate_and_route(
            source_vertical="PRISM-kalshi",
            dest_vertical="prism-director",
            message_type="EvidenceUpdate",
            payload=payload,
        )
        self.assertEqual(validated["feature_summary"]["api_key"], "[REDACTED]")

    def test_streaming_update_is_incremental(self) -> None:
        from src.prism_director.live_kalshi.workflow import StreamingPosteriorStore

        store = StreamingPosteriorStore(prior_alpha=1.0, prior_beta=1.0)
        s1 = store.update(market_id="M1", y_eff=1.0, n_eff=1.0)
        self.assertEqual((s1["alpha"], s1["beta"]), (2.0, 1.0))
        s2 = store.update(market_id="M1", y_eff=0.0, n_eff=2.0)
        self.assertEqual((s2["alpha"], s2["beta"]), (2.0, 3.0))


if __name__ == "__main__":
    unittest.main()
