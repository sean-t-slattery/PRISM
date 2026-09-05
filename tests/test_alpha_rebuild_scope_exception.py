from __future__ import annotations

import copy
import unittest
from pathlib import Path

from src.prism_director.alpha_rebuild.scope_exception import (
    load_scope_exception,
    validate_scope_exception,
)


REPO_ROOT = Path(__file__).resolve().parents[1]
EXCEPTION_PATH = REPO_ROOT / "docs/project-plan/alpha-rebuild/A0_CREDENTIAL_SCOPE_EXCEPTION.json"


class TestCredentialScopeException(unittest.TestCase):
    def setUp(self) -> None:
        self.payload = load_scope_exception(EXCEPTION_PATH)

    def test_checked_in_exception_is_narrow_and_valid(self) -> None:
        self.assertEqual(validate_scope_exception(self.payload), [])

    def test_exception_cannot_claim_venue_least_privilege_passed(self) -> None:
        altered = copy.deepcopy(self.payload)
        altered["observed_credential"]["least_privilege_test"] = "PASS"
        self.assertIn("least_privilege_must_remain_waived_not_passed", validate_scope_exception(altered))

    def test_exception_cannot_enable_post_or_mutation(self) -> None:
        altered = copy.deepcopy(self.payload)
        altered["compensating_controls"]["rest_method_allowlist"] = ["GET", "POST"]
        altered["compensating_controls"]["maximum_venue_mutations"] = 1
        errors = validate_scope_exception(altered)
        self.assertIn("rest_allowlist_must_be_get_only", errors)
        self.assertIn("venue_mutation_limit_must_be_zero", errors)

    def test_exception_cannot_reach_shadow_without_new_review(self) -> None:
        altered = copy.deepcopy(self.payload)
        altered["phase_scope"]["latest_authorized_online_epoch"] = "A6"
        self.assertIn("exception_must_end_at_a1", validate_scope_exception(altered))


if __name__ == "__main__":
    unittest.main()
