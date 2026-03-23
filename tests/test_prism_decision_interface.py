from __future__ import annotations

import os
import unittest
from unittest import mock

from src.prism_director.trading.prism_decision import build_prism_decision
from scripts.run_prism_driven_demo_validation import execute_from_decision, gate_ok_for_execute


class _FakeRest:
    pass


class TestPrismDecisionInterface(unittest.TestCase):
    def test_trade_decision_contains_required_fields(self) -> None:
        market = {
            "ticker": "DEMO-TICKER-1",
            "yes_bid_dollars": "0.48",
            "yes_ask_dollars": "0.49",
            "no_bid_dollars": "0.50",
            "no_ask_dollars": "0.51",
        }
        # Strong YES tape to push posterior mean upward.
        trades = [{"side": "yes", "count": 10} for _ in range(50)]

        d = build_prism_decision(
            run_id="r1",
            market=market,
            raw_trades=trades,
            policy_cfg={
                "min_edge": -0.01,  # permit trade in unit test
                "min_confidence": 0.0,
                "max_notional_cents": 500,
                "max_count": 5,
            },
        )

        self.assertIn("decision", d)
        self.assertIn("posterior", d)
        self.assertIn("recommendation", d)
        self.assertIn("prior_components", d)
        self.assertIn("likelihood_inputs", d)
        self.assertIn("offsets_applied", d)

        self.assertIn(d["decision"], {"TRADE", "NO_TRADE"})
        if d["decision"] == "TRADE":
            self.assertGreater(int(d["recommendation"]["recommended_count"]), 0)
            self.assertIn(d["recommendation"]["side"], {"yes", "no"})
            self.assertTrue(str(d.get("decision_artifact_id", "")).startswith("prismdec_"))

    def test_no_trade_when_missing_ask_surface(self) -> None:
        market = {
            "ticker": "DEMO-TICKER-2",
            # both asks missing and bids missing so fallback cannot infer asks
        }
        d = build_prism_decision(run_id="r2", market=market, raw_trades=[])
        self.assertEqual(d["decision"], "NO_TRADE")
        self.assertEqual(d["no_trade_reason"], "missing_ask_surface")

    def test_gate_fail_closed(self) -> None:
        with mock.patch.dict(os.environ, {}, clear=True):
            ok, checks = gate_ok_for_execute("X")
        self.assertFalse(ok)
        self.assertFalse(checks["env_demo"])
        self.assertFalse(checks["write_enable"])
        self.assertFalse(checks["token_match"])

    def test_execute_skips_when_no_trade(self) -> None:
        d = {"market_id": "M1", "decision": "NO_TRADE"}
        out = execute_from_decision(rest=_FakeRest(), decision=d, run_id="r3", max_observe_s=1)
        self.assertEqual(out["execution"], "skipped_no_trade")

    def test_execute_blocks_without_posterior_artifact(self) -> None:
        d = {
            "market_id": "M2",
            "decision": "TRADE",
            "recommendation": {"side": "yes", "recommended_count": 1, "max_entry_price_cents": 50},
            # posterior intentionally missing
        }
        out = execute_from_decision(rest=_FakeRest(), decision=d, run_id="r4", max_observe_s=1)
        self.assertEqual(out["execution"], "blocked_missing_posterior_artifact")


if __name__ == "__main__":
    unittest.main()
