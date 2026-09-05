"""Safety and evidence helpers for PRISM's alpha-rebuild program.

Nothing in this package authorizes market scanning for execution, demo orders,
or production orders.  It exists to make the status-board gates executable and
auditable while the program is research- and read-only.
"""

from .write_boundary import (
    ALPHA_REBUILD_PROGRAM_STATE,
    LegacyWriteSurfaceRetired,
    assert_legacy_write_entrypoint_retired,
    write_execution_gate,
)

__all__ = [
    "ALPHA_REBUILD_PROGRAM_STATE",
    "LegacyWriteSurfaceRetired",
    "assert_legacy_write_entrypoint_retired",
    "write_execution_gate",
]
