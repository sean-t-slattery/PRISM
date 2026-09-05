from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from src.prism_director.alpha_rebuild.a1_capture import (
    executable_quote,
    select_event_markets,
    validate_capture_spec,
    validate_partition_manifest,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = REPO_ROOT / "docs/project-plan/alpha-rebuild/A1_CAPTURE_SPEC.json"
COHORT_SPEC_PATH = REPO_ROOT / "docs/project-plan/alpha-rebuild/A1_CAPTURE_SPEC_V2.json"
RETRY_COHORT_SPEC_PATH = REPO_ROOT / "docs/project-plan/alpha-rebuild/A1_CAPTURE_SPEC_V3.json"
SEED_POINTER_PATH = REPO_ROOT / "docs/project-plan/alpha-rebuild/A1_SEED_CAPTURE.json"
CANDIDATE_POINTER_PATH = REPO_ROOT / "docs/project-plan/alpha-rebuild/A1_CANDIDATE_CAPTURE.json"


def market(ticker: str, event: str, close_time: str, **overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "ticker": ticker,
        "event_ticker": event,
        "market_type": "binary",
        "status": "open",
        "close_time": close_time,
        "is_provisional": False,
        "mve_collection_ticker": None,
        "yes_bid_dollars": "0.4000",
        "yes_ask_dollars": "0.4500",
        "no_bid_dollars": "0.5500",
        "no_ask_dollars": "0.6000",
    }
    payload.update(overrides)
    return payload


class TestA1Capture(unittest.TestCase):
    def setUp(self) -> None:
        self.spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))

    def test_checked_in_spec_is_strictly_public_and_valid(self) -> None:
        self.assertEqual(validate_capture_spec(self.spec), [])
        cohort_spec = json.loads(COHORT_SPEC_PATH.read_text(encoding="utf-8"))
        self.assertEqual(validate_capture_spec(cohort_spec), [])
        self.assertTrue(cohort_spec["lineage"]["require_clean_source_tree_at_start"])
        collection = cohort_spec["collection"]
        self.assertGreaterEqual(
            (collection["snapshot_count"] - 1) * collection["interval_seconds"],
            collection["minimum_collection_duration_seconds"],
        )
        retry_spec = json.loads(RETRY_COHORT_SPEC_PATH.read_text(encoding="utf-8"))
        self.assertEqual(validate_capture_spec(retry_spec), [])
        self.assertEqual(retry_spec["supersedes_spec_id"], cohort_spec["spec_id"])
        self.assertGreater(
            retry_spec["selection"]["maximum_seconds_to_close"],
            cohort_spec["selection"]["maximum_seconds_to_close"],
        )

    def test_spec_rejects_authentication_or_price_selection(self) -> None:
        altered = copy.deepcopy(self.spec)
        altered["source"]["authentication"] = "REQUIRED"
        altered["selection"]["price_or_liquidity_used_for_selection"] = True
        errors = validate_capture_spec(altered)
        self.assertIn("authentication_must_be_disabled", errors)
        self.assertIn("selection_must_not_use_price_or_liquidity", errors)

    def test_selection_uses_earliest_whole_event_and_excludes_mve(self) -> None:
        selection = copy.deepcopy(self.spec["selection"])
        selection["minimum_markets"] = 2
        values = [
            market("B-2", "B", "2026-09-05T04:00:00Z"),
            market("A-2", "A", "2026-09-05T03:00:00Z"),
            market("A-1", "A", "2026-09-05T03:00:00Z"),
            market("B-1", "B", "2026-09-05T04:00:00Z"),
            market("MVE-1", "MVE", "2026-09-05T02:40:00Z", mve_collection_ticker="COMBO"),
            market("MVE-2", "MVE", "2026-09-05T02:40:00Z", mve_collection_ticker="COMBO"),
        ]
        selected = select_event_markets(
            values,
            collection_start="2026-09-05T02:30:00Z",
            selection=selection,
        )
        self.assertEqual([item["ticker"] for item in selected], ["A-1", "A-2"])

    def test_open_filter_accepts_active_payload_status(self) -> None:
        selection = copy.deepcopy(self.spec["selection"])
        selection["minimum_markets"] = 1
        selected = select_event_markets(
            [market("A-1", "A", "2026-09-05T03:00:00Z", status="active")],
            collection_start="2026-09-05T02:30:00Z",
            selection=selection,
        )
        self.assertEqual(selected[0]["ticker"], "A-1")

    def test_executable_quote_flags_two_sided_and_crossed(self) -> None:
        quote = executable_quote(market("A-1", "A", "2026-09-05T03:00:00Z"))
        self.assertTrue(quote["two_sided"])
        self.assertFalse(quote["crossed"])
        crossed = executable_quote(
            market(
                "A-2",
                "A",
                "2026-09-05T03:00:00Z",
                yes_bid_dollars="0.6000",
                yes_ask_dollars="0.5000",
            )
        )
        self.assertTrue(crossed["crossed"])

    def test_checked_in_seed_partition_revalidates_offline(self) -> None:
        pointer = json.loads(SEED_POINTER_PATH.read_text(encoding="utf-8"))
        manifest = REPO_ROOT / pointer["manifest"]
        report = validate_partition_manifest(manifest, repo_root=REPO_ROOT)
        self.assertEqual(report["status"], "PASS", report["errors"])
        self.assertEqual(report["manifest_sha256"], pointer["manifest_sha256"])
        self.assertEqual(report["recalculated_quality"]["seed_gate"], "PASS")
        self.assertEqual(report["recalculated_quality"]["a1_exit_gate"], "NO_GO")

    def test_checked_in_candidate_partition_revalidates_offline(self) -> None:
        pointer = json.loads(CANDIDATE_POINTER_PATH.read_text(encoding="utf-8"))
        manifest = REPO_ROOT / pointer["manifest"]
        report = validate_partition_manifest(manifest, repo_root=REPO_ROOT)
        self.assertEqual(report["status"], "PASS", report["errors"])
        self.assertEqual(report["manifest_sha256"], pointer["manifest_sha256"])
        quality = report["recalculated_quality"]
        self.assertEqual(quality["seed_gate"], "PASS")
        self.assertEqual(quality["a1_exit_gate"], "NO_GO")
        self.assertGreaterEqual(
            quality["quality"]["observed_duration_seconds"],
            pointer["observed_duration_seconds"],
        )


if __name__ == "__main__":
    unittest.main()
