from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, List

from state_store import StateStore


LEDGER_ENTRIES = "ledger_entries.jsonl"
LEDGER_SUMMARY = "ledger_summary.json"


@dataclass
class LedgerSummary:
    run_id: str
    session_id: str
    as_of_ts: str
    cash: float
    reserved: float
    realized_pnl: float
    unrealized_pnl: float


class Ledger:
    def __init__(self, store: StateStore, run_id: str, session_id: str, initial_cash: float) -> None:
        self.store = store
        self.run_id = run_id
        self.session_id = session_id
        existing = self.store.read_json(LEDGER_SUMMARY, default={})
        if existing:
            self.summary = LedgerSummary(**existing)
        else:
            self.summary = LedgerSummary(
                run_id=run_id,
                session_id=session_id,
                as_of_ts=self.store.now_iso(),
                cash=float(initial_cash),
                reserved=0.0,
                realized_pnl=0.0,
                unrealized_pnl=0.0,
            )
            self.persist_summary()

    def persist_summary(self) -> None:
        self.summary.as_of_ts = self.store.now_iso()
        self.store.atomic_write_json(LEDGER_SUMMARY, asdict(self.summary))

    def apply_event(
        self,
        event_type: str,
        cash_delta: float = 0.0,
        reserved_delta: float = 0.0,
        realized_pnl_delta: float = 0.0,
        unrealized_pnl_delta: float = 0.0,
        metadata: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        self.summary.cash += float(cash_delta)
        self.summary.reserved += float(reserved_delta)
        self.summary.realized_pnl += float(realized_pnl_delta)
        self.summary.unrealized_pnl += float(unrealized_pnl_delta)
        self.summary.as_of_ts = self.store.now_iso()

        rec = {
            "ts": self.summary.as_of_ts,
            "run_id": self.run_id,
            "session_id": self.session_id,
            "event_type": event_type,
            "cash_delta": float(cash_delta),
            "reserved_delta": float(reserved_delta),
            "realized_pnl_delta": float(realized_pnl_delta),
            "unrealized_pnl_delta": float(unrealized_pnl_delta),
            "cash_after": self.summary.cash,
            "reserved_after": self.summary.reserved,
            "realized_pnl_after": self.summary.realized_pnl,
            "unrealized_pnl_after": self.summary.unrealized_pnl,
            "metadata": metadata or {},
        }
        self.store.append_jsonl(LEDGER_ENTRIES, rec)
        self.persist_summary()
        return rec

    def entries(self) -> List[Dict[str, Any]]:
        return self.store.read_jsonl(LEDGER_ENTRIES)

    def snapshot(self) -> Dict[str, Any]:
        return asdict(self.summary)
