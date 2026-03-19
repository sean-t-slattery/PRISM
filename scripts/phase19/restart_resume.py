from __future__ import annotations

from typing import Any, Dict, List

from ledger import Ledger
from position_book import PositionBook
from state_store import StateStore
from trade_fill_journal import TradeFillJournal


def load_resume_state(store: StateStore, run_id: str, session_id: str, initial_cash: float) -> Dict[str, Any]:
    ledger = Ledger(store=store, run_id=run_id, session_id=session_id, initial_cash=initial_cash)
    book = PositionBook(store=store)
    journal = TradeFillJournal(store=store, run_id=run_id, session_id=session_id)

    return {
        "ledger": ledger,
        "position_book": book,
        "journal": journal,
        "snapshot": {
            "ledger": ledger.snapshot(),
            "position_book": book.snapshot(),
            "intent_count": len(journal.intents()),
            "fill_count": len(journal.fills()),
        },
    }


def resume_with_fills(
    store: StateStore,
    run_id: str,
    session_id: str,
    initial_cash: float,
    replay_fills: List[Dict[str, Any]],
    lock_timeout_s: float = 5.0,
    max_retries: int = 3,
) -> Dict[str, Any]:
    # snapshot loading happens inside lock for each mutation to avoid stale state writes under contention.

    applied = 0
    skipped = 0
    lock_timeouts = 0
    malformed = 0

    for fill in replay_fills:
        attempts = 0
        while True:
            attempts += 1
            try:
                with store.interprocess_lock(timeout_s=lock_timeout_s):
                    # Rehydrate inside lock to avoid stale writer snapshots across processes.
                    ledger = Ledger(store=store, run_id=run_id, session_id=session_id, initial_cash=initial_cash)
                    book = PositionBook(store=store)
                    journal = TradeFillJournal(store=store, run_id=run_id, session_id=session_id)

                    ok, rec = journal.record_fill(fill)
                    if not ok:
                        skipped += 1
                        break

                    qty = float(fill.get("qty", 0.0))
                    price = float(fill.get("price", 0.0))
                    fee = float(fill.get("fee_usd", 0.0))
                    side = str(fill.get("side", "BUY")).upper()
                    signed_cash = -qty * price - fee if side in ("BUY", "YES") else (qty * price - fee)

                    ledger.apply_event(
                        event_type="fill_applied",
                        cash_delta=signed_cash,
                        metadata={"fill_id": rec["fill_id"], "market_id": fill.get("market_id"), "strategy_id": fill.get("strategy_id")},
                    )
                    from position_book import FillEffect

                    book.apply_fill(
                        FillEffect(
                            market_id=str(fill.get("market_id", "UNKNOWN")),
                            strategy_id=str(fill.get("strategy_id", "UNKNOWN")),
                            side=side,
                            qty=qty,
                            price=price,
                        )
                    )
                    applied += 1
                    break
            except ValueError:
                malformed += 1
                break
            except TimeoutError:
                lock_timeouts += 1
                if attempts >= max_retries:
                    break

    final_ledger = Ledger(store=store, run_id=run_id, session_id=session_id, initial_cash=initial_cash)
    final_book = PositionBook(store=store)
    final_journal = TradeFillJournal(store=store, run_id=run_id, session_id=session_id)

    return {
        "applied_fills": applied,
        "skipped_duplicates": skipped,
        "malformed_rejected": malformed,
        "lock_timeouts": lock_timeouts,
        "ledger": final_ledger.snapshot(),
        "position_book": final_book.snapshot(),
        "fills_total": len(final_journal.fills()),
    }
