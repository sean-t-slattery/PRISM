# KALSHI_DEMO_LOCAL_STATE_COHERENCE_NOTE

## Scope
Evaluate whether PRISM captured enough local evidence to audit write lifecycle when venue read surfaces were ambiguous.

## Findings
- Prior capture was insufficiently rich for lag diagnosis.
- After instrumentation update, capture now includes:
  - pre/post user_data timestamps
  - explicit order_id/client_order_id carry-through
  - current + historical order snapshots
  - fills snapshot
  - cancel/decrease response captures

## Sufficiency judgement
- Local capture is now sufficient for auditability of submission and immediate follow-up behavior.
- It is still not a replacement for fully coherent venue-side lifecycle visibility.

## Implication
A later bounded write rerun can now isolate venue lag vs integration bugs with stronger evidence quality.
