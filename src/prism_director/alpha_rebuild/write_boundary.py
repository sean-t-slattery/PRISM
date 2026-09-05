"""Hard read-only boundary for the alpha-rebuild program.

The status board deliberately resets PRISM to research and read-only work.
This module makes that state explicit in code: no environment variable,
approval-token-shaped string, or legacy script can turn it into an order
placement path.  Re-enabling a mutation path requires a reviewed code change
after the board's A0--A7 gates and explicit user authorization; it is not a
runtime toggle.
"""

from __future__ import annotations

import json
from typing import Any, Mapping, NoReturn


ALPHA_REBUILD_PROGRAM_STATE = "ALPHA_REBUILD_RESEARCH_AND_READ_ONLY"
RETIREMENT_EXIT_CODE = 3


class LegacyWriteSurfaceRetired(RuntimeError):
    """Raised whenever a pre-rebuild order mutation surface is invoked."""


def write_execution_gate() -> Mapping[str, bool]:
    """Return the immutable program-level write gate.

    Keeping this as a data shape makes legacy diagnostics able to record the
    reason for refusal without providing a configurable approval path.
    """

    return {
        "program_research_and_read_only": False,
        "legacy_write_surfaces_retired": False,
        "explicit_user_pilot_authorization_present": False,
    }


def retirement_record(entrypoint: str) -> dict[str, Any]:
    """Build a machine-readable refusal record for a retired entrypoint."""

    return {
        "status": "RETIRED_ALPHA_REBUILD_READ_ONLY",
        "program_state": ALPHA_REBUILD_PROGRAM_STATE,
        "entrypoint": entrypoint,
        "reason": (
            "Legacy demo/production mutation paths are retired. The current "
            "program permits research and read-only work only."
        ),
        "re_enablement": (
            "Requires a reviewed code change after A0-A7 evidence gates and "
            "explicit scoped user authorization; no runtime flag can enable it."
        ),
    }


def assert_legacy_write_entrypoint_retired(entrypoint: str) -> NoReturn:
    """Emit a refusal record and stop before a legacy script can do work."""

    print(json.dumps(retirement_record(entrypoint), sort_keys=True))
    raise SystemExit(RETIREMENT_EXIT_CODE)


def raise_write_surface_retired(operation: str) -> NoReturn:
    """Fail closed inside the connector before any HTTP mutation is constructed."""

    raise LegacyWriteSurfaceRetired(
        f"{operation} is retired while PRISM is in {ALPHA_REBUILD_PROGRAM_STATE}; "
        "the connector is read-only."
    )
