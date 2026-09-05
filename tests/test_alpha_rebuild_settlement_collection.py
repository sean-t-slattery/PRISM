from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "scripts" / "alpha_rebuild" / "collect_a1_settlements.py"
SETTLEMENT_APPEND_MANIFEST = (
    REPO_ROOT
    / "data/alpha_rebuild/a1_settlement/source=kalshi_public/date=2026-09-05/"
    "partition=20260905T195144.882467Z-51b02500/SETTLEMENT_APPEND_MANIFEST.json"
)
SPEC = importlib.util.spec_from_file_location("collect_a1_settlements", SCRIPT_PATH)
assert SPEC and SPEC.loader
settlements = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(settlements)


class TestA1SettlementCollection(unittest.TestCase):
    def test_settled_yes_record_is_provenance_backed(self) -> None:
        raw_entry = {
            "status": "PASS",
            "arrival_ts": "2026-09-05T20:00:00Z",
            "ingested_at": "2026-09-05T20:00:01Z",
            "raw_payload_ref": "data/alpha_rebuild/a1_settlement/raw/0001.json",
            "payload_sha256": "a" * 64,
        }
        record = settlements.resolution_from_market(
            ticker="KXTEST-1",
            event_ticker="KXTEST",
            candidate_partition="data/alpha_rebuild/a1/partition=candidate",
            candidate_manifest_sha256="b" * 64,
            market={"status": "settled", "result": "yes", "settlement_ts": "2026-09-05T19:59:00Z"},
            raw_entry=raw_entry,
        )
        self.assertEqual(record["resolution_label"], 1)
        self.assertEqual(record["resolution_source"], "kalshi_public_trade_api_v2_market_by_ticker")
        self.assertEqual(record["resolution_ts"], "2026-09-05T19:59:00Z")
        self.assertEqual(record["label_frozen_at"], "2026-09-05T20:00:01Z")
        self.assertIsNone(record["exclusion_or_ambiguity_reason"])

    def test_unsettled_or_failed_record_does_not_infer_label(self) -> None:
        raw_entry = {
            "status": "PASS",
            "arrival_ts": "2026-09-05T20:00:00Z",
            "ingested_at": "2026-09-05T20:00:01Z",
            "raw_payload_ref": "data/alpha_rebuild/a1_settlement/raw/0001.json",
            "payload_sha256": "a" * 64,
        }
        unsettled = settlements.resolution_from_market(
            ticker="KXTEST-1",
            event_ticker="KXTEST",
            candidate_partition="data/alpha_rebuild/a1/partition=candidate",
            candidate_manifest_sha256="b" * 64,
            market={"status": "active", "result": None},
            raw_entry=raw_entry,
        )
        self.assertIsNone(unsettled["resolution_label"])
        self.assertEqual(unsettled["exclusion_or_ambiguity_reason"], "MARKET_NOT_SETTLED_OR_RESULT_UNAVAILABLE")
        failed = settlements.resolution_from_market(
            ticker="KXTEST-1",
            event_ticker="KXTEST",
            candidate_partition="data/alpha_rebuild/a1/partition=candidate",
            candidate_manifest_sha256="b" * 64,
            market=None,
            raw_entry={**raw_entry, "status": "FAIL"},
        )
        self.assertIsNone(failed["resolution_label"])
        self.assertEqual(failed["exclusion_or_ambiguity_reason"], "SETTLEMENT_REQUEST_FAILED")

    def test_settled_result_without_venue_timestamp_is_not_a_complete_label(self) -> None:
        raw_entry = {
            "status": "PASS",
            "arrival_ts": "2026-09-05T20:00:00Z",
            "ingested_at": "2026-09-05T20:00:01Z",
            "raw_payload_ref": "data/alpha_rebuild/a1_settlement/raw/0001.json",
            "payload_sha256": "a" * 64,
        }
        record = settlements.resolution_from_market(
            ticker="KXTEST-1",
            event_ticker="KXTEST",
            candidate_partition="data/alpha_rebuild/a1/partition=candidate",
            candidate_manifest_sha256="b" * 64,
            market={"status": "settled", "result": "no"},
            raw_entry=raw_entry,
        )
        self.assertIsNone(record["resolution_label"])
        self.assertEqual(record["exclusion_or_ambiguity_reason"], "SETTLEMENT_TIMESTAMP_UNAVAILABLE")

    def test_complete_label_check_requires_each_expected_ticker_and_timestamp(self) -> None:
        labels = [
            {
                "market_ticker": "A",
                "resolution_label": 1,
                "resolution_source": "kalshi_public_trade_api_v2_market_by_ticker",
                "resolution_ts": "2026-09-05T20:00:00Z",
            },
            {
                "market_ticker": "B",
                "resolution_label": 0,
                "resolution_source": "kalshi_public_trade_api_v2_market_by_ticker",
                "resolution_ts": "2026-09-05T20:00:00Z",
            },
        ]
        self.assertTrue(settlements.labels_are_complete(labels, expected_tickers=["A", "B"]))
        self.assertFalse(settlements.labels_are_complete(labels[:1], expected_tickers=["A", "B"]))
        self.assertFalse(
            settlements.labels_are_complete(
                [{**labels[0], "resolution_ts": None}, labels[1]], expected_tickers=["A", "B"]
            )
        )

    def test_combined_cohort_is_linked_and_requires_fresh_independent_review(self) -> None:
        pointer_path = REPO_ROOT / "docs/project-plan/alpha-rebuild/A1_CANDIDATE_CAPTURE.json"
        pointer, candidate_manifest_path, candidate_manifest = settlements.load_and_validate_candidate(pointer_path)
        settlement_manifest = json.loads(SETTLEMENT_APPEND_MANIFEST.read_text(encoding="utf-8"))
        labels = [
            {
                "market_ticker": ticker,
                "event_ticker": candidate_manifest["selected_event_ticker"],
                "resolution_label": 1 if index == 0 else 0,
                "resolution_source": "kalshi_public_trade_api_v2_market_by_ticker",
                "resolution_ts": "2026-09-12T14:00:00Z",
                "label_observed_at": "2026-09-12T15:00:00Z",
                "label_frozen_at": "2026-09-12T15:00:01Z",
                "label_freeze_rule": "AVAILABLE_ONLY_AFTER_FIRST_CAPTURED_SETTLED_PAYLOAD",
                "raw_payload_ref": f"fixture/{ticker}.json",
                "payload_sha256": "a" * 64,
                "exclusion_or_ambiguity_reason": None,
            }
            for index, ticker in enumerate(candidate_manifest["selected_market_tickers"])
        ]
        original_resolution = (candidate_manifest_path.parent / "RESOLUTION_LINKAGE.json").read_bytes()
        with tempfile.TemporaryDirectory(dir=REPO_ROOT) as temp_root:
            result = settlements.build_combined_cohort(
                pointer_path=pointer_path,
                pointer=pointer,
                candidate_manifest_path=candidate_manifest_path,
                candidate_manifest=candidate_manifest,
                settlement_manifest_path=SETTLEMENT_APPEND_MANIFEST,
                settlement_manifest=settlement_manifest,
                labels=labels,
                out_root=Path(temp_root),
            )
            combined = json.loads((REPO_ROOT / result["manifest"]).read_text(encoding="utf-8"))
        self.assertEqual(result["a1_exit_gate"], "PASS_PENDING_INDEPENDENT_REVIEW")
        self.assertEqual(combined["input_partition_policy"], "INPUT_PARTITIONS_ARE_IMMUTABLE_AND_REFERENCED_BY_HASH")
        self.assertIn("does not self-certify A1 exit", combined["promotion_effect"])
        self.assertEqual((candidate_manifest_path.parent / "RESOLUTION_LINKAGE.json").read_bytes(), original_resolution)


if __name__ == "__main__":
    unittest.main()
