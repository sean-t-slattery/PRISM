# A1 Settlement Append — 2026-09-05T19:51:45Z

**Result:** **NO LABELS AVAILABLE / A1 REMAINS NO-GO**

The public, unauthenticated `GET /markets/{ticker}` collector checked every
contract in the candidate `KXHIGHNY-26SEP05` event. All six requests passed,
but each contract was still `active` with no result or settlement timestamp.
The immutable append records each raw response, arrival time, hash, and the
explicit `MARKET_NOT_SETTLED_OR_RESULT_UNAVAILABLE` reason. No credential or
order-mutation surface was used.

The capture partition remains unchanged. The collector writes only a new
settlement partition and refuses to count a settlement result as an A1 label
unless the source supplies a `settlement_ts`. Its manifest and exact counts are
anchored by [A1_SETTLEMENT_APPEND_20260905T195144Z.json](A1_SETTLEMENT_APPEND_20260905T195144Z.json).

The candidate's recorded `expiration_time` is `2026-09-12T14:00:00Z`. A
public-read-only scheduled check is retained for after that time. When all six
provenance-backed labels are available, freeze a new combined manifest and
quality report, then obtain a new independent review; neither the collector
nor this record can promote A1.
