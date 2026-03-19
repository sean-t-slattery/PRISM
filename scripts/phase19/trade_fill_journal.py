from __future__ import annotations

from typing import Any, Dict, List, Tuple

from state_store import StateStore


TRADE_INTENTS = "trade_intents.jsonl"
FILLS = "fills_journal.jsonl"
DEDUPE = "dedupe_index.json"


class TradeFillJournal:
    def __init__(self, store: StateStore, run_id: str, session_id: str) -> None:
        self.store = store
        self.run_id = run_id
        self.session_id = session_id
        self._dedupe = self.store.read_json(DEDUPE, default={"seen_fill_ids": []})
        self._seen = set(self._dedupe.get("seen_fill_ids", []))

    def _persist_dedupe(self) -> None:
        self.store.atomic_write_json(DEDUPE, {"seen_fill_ids": sorted(self._seen), "as_of_ts": self.store.now_iso()})

    def record_intent(self, intent: Dict[str, Any]) -> Dict[str, Any]:
        rec = {
            "ts": self.store.now_iso(),
            "run_id": self.run_id,
            "session_id": self.session_id,
            **intent,
        }
        self.store.append_jsonl(TRADE_INTENTS, rec)
        return rec

    def record_fill(self, fill: Dict[str, Any]) -> Tuple[bool, Dict[str, Any]]:
        fill_id = str(fill.get("idempotency_key") or fill.get("fill_id") or "")
        if not fill_id:
            raise ValueError("fill must include idempotency_key or fill_id")

        # Always refresh from persisted index to reduce stale in-memory dedupe views under process contention.
        latest = self.store.read_json(DEDUPE, default={"seen_fill_ids": []})
        self._seen = set(latest.get("seen_fill_ids", []))

        if fill_id in self._seen:
            return False, {"skipped": True, "reason": "duplicate_fill", "fill_id": fill_id}

        self._seen.add(fill_id)
        rec = {
            "ts": self.store.now_iso(),
            "run_id": self.run_id,
            "session_id": self.session_id,
            **fill,
            "fill_id": fill_id,
        }
        self.store.append_jsonl(FILLS, rec)
        self._persist_dedupe()
        return True, rec

    def intents(self) -> List[Dict[str, Any]]:
        return self.store.read_jsonl(TRADE_INTENTS)

    def fills(self) -> List[Dict[str, Any]]:
        return self.store.read_jsonl(FILLS)
