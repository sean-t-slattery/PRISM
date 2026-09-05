from __future__ import annotations

import json
import unittest
from pathlib import Path

from src.prism_director.alpha_rebuild.idempotency import decide_recovery, validate_idempotency_contract


REPO_ROOT = Path(__file__).resolve().parents[1]
CONTRACT = REPO_ROOT / "docs/project-plan/alpha-rebuild/A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json"


class TestAlphaRebuildIdempotencyContract(unittest.TestCase):
    def test_frozen_contract_passes_and_never_authorizes_mutation(self) -> None:
        contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
        self.assertEqual(validate_idempotency_contract(contract), [])
        for scenario in contract["scenarios"]:
            self.assertIs(scenario["expected"]["automatic_mutation_allowed"], False)

    def test_ambiguous_timeout_with_no_observation_fails_closed(self) -> None:
        decision = decide_recovery(
            transport_outcome="ambiguous",
            observed_order_ids=(),
            observed_fill_order_ids=(),
            read_reconciliation_complete=True,
        )
        self.assertEqual(decision.disposition, "HALT_MANUAL_REVIEW")
        self.assertFalse(decision.automatic_mutation_allowed)

    def test_fill_observation_prevents_retry_even_without_order_snapshot(self) -> None:
        decision = decide_recovery(
            transport_outcome="ambiguous",
            observed_order_ids=(),
            observed_fill_order_ids=("venue-order-1",),
            read_reconciliation_complete=False,
        )
        self.assertEqual(decision.disposition, "DO_NOT_RETRY_RECONCILE_EXISTING")
        self.assertFalse(decision.automatic_mutation_allowed)

    def test_duplicate_conflict_requires_read_reconciliation(self) -> None:
        decision = decide_recovery(transport_outcome="rejected", http_status=409)
        self.assertEqual(decision.disposition, "RECONCILE_DUPLICATE_CLIENT_ID")
        self.assertNotIn("submit", decision.allowed_next_actions)


if __name__ == "__main__":
    unittest.main()
