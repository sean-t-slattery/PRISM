# A1 point-in-time seed capture

**Capture:** `20260905T023254.129269Z-ac9f61a8`

**Result:** **SEED GATE PASS / A1 EXIT NO-GO**

The first successful A1 partition captured five snapshots across all ten
markets in the pre-registered `KXTEMPNYCH-26SEP0423` event. Selection used the
series, lifecycle status, non-MVE flag, binary type, and close time only; price
and liquidity did not select markets. Public production endpoints were called
with `use_auth=False`, so the demo read/write credential was not transmitted.

The immutable partition contains:

- 106 successful GET response captures with verified payload hashes;
- 151 canonical lifecycle, quote, book, and trade records;
- 50 executable-quote records with complete market/snapshot coverage;
- explicit source/arrival/ingestion timestamps and raw payload references;
- a resolution-linkage file whose ten labels correctly remain unavailable;
- an as-of manifest and reproducible data-quality report.

The seed quality gate passes with zero request failures, crossed quotes,
duplicate record IDs, contract violations, or raw-hash failures. Two-sided
quote coverage is 40%.

A1 does not exit from this partition. Its observation duration is 32.021176
seconds against the pre-registered 900-second minimum, and the event had not
settled, so resolution linkage is incomplete. More pre-close capture plus a
post-settlement resolution partition and independent review are required.

The pointer and exact manifest hash are in
[`A1_SEED_CAPTURE.json`](A1_SEED_CAPTURE.json).
