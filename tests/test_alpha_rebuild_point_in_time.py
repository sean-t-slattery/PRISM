from __future__ import annotations

import unittest
from pathlib import Path

from src.prism_director.alpha_rebuild.point_in_time import (
    EVENT_SCHEMA_VERSION,
    audit_legacy_csv,
    legacy_candidate_report,
    validate_event_record,
)


REPO_ROOT = Path(__file__).resolve().parents[1]


def _valid_record() -> dict[str, object]:
    return {
        "record_id": "demo:trade:1",
        "schema_version": EVENT_SCHEMA_VERSION,
        "source": "fixture",
        "event_type": "trade",
        "market_ticker": "DEMO-1",
        "source_event_ts": "2026-01-01T00:00:00.000Z",
        "arrival_ts": "2026-01-01T00:00:00.010Z",
        "ingested_at": "2026-01-01T00:00:00.020Z",
        "source_sequence": "1",
        "payload_sha256": "a" * 64,
        "raw_payload_ref": "raw/source=fixture/date=2026-01-01/part-000.jsonl",
    }


class TestPointInTimeContract(unittest.TestCase):
    def test_valid_record_has_no_contract_violations(self) -> None:
        self.assertEqual(validate_event_record(_valid_record()), [])

    def test_rejects_event_that_arrives_before_source_time(self) -> None:
        record = _valid_record()
        record["arrival_ts"] = "2025-12-31T23:59:59.999Z"
        violations = validate_event_record(record)
        self.assertIn("source_event_after_arrival", violations)

    def test_legacy_resolved_dataset_is_not_relabelled_as_canonical(self) -> None:
        path = REPO_ROOT / "data/remediation/block_b/remediated_resolved_dataset.csv"
        audit = audit_legacy_csv(path)
        self.assertEqual(audit.rows, 45)
        self.assertFalse(audit.eligible)
        self.assertEqual(audit.arrival_timestamp_present, 0)
        self.assertEqual(audit.executable_quote_fields_present, 0)
        self.assertIn("payload_sha256", audit.missing_canonical_fields)

        report = legacy_candidate_report(path)
        self.assertEqual(report["eligibility"], "NOT_ELIGIBLE")
        self.assertIn("missing_arrival_timestamps", report["hard_failures"])
        self.assertIn("missing_executable_quotes", report["hard_failures"])


if __name__ == "__main__":
    unittest.main()
