# A0 independent review

**Reviewed:** 2026-09-05T02:28:28Z
**Frozen commit:** `14246344eafd34ae4456f42d4061329fbb3ed4d1`
**Frozen tree:** `914bd77fa749801e57bb432a233918d2631105ee`
**Verdict:** **PASS WITH EXCEPTION — A1 PUBLIC READ-ONLY DATA FOUNDATION ONLY**

## Independent-review statement

This adjudication was performed in a separate delegated reviewer context. The
reviewer did not author or alter the frozen commit or its evidence, performed
the checks in a detached worktree, made no Kalshi request, and made no dataset,
model, status-board, source, or test change. The only outputs are this review
and its machine-readable companion. This is independent repository-role review,
not external third-party assurance.

## Decision

A0.2 may exit under the recorded user exception, and the program director may
advance the board to begin A1's public read-only data foundation. The decision
is narrow:

- The installed demo credential still advertises `read` and `write`.
  Venue-side least privilege is **waived, not passed**.
- Production public REST capture passed. Protected production account reads
  returned `401`, and the production WebSocket check failed. Production account
  lifecycle and production WebSocket parity remain **unproven**.
- No mutation is authorized. A6-A8, shadow operation, strategy promotion,
  capital use, alpha claims, and any pilot remain blocked.
- This permits A1 to start; it does not constitute an A1 data-quality pass.

The exception is acceptable for this narrow step because public production
market data does not require account authority, and the frozen application
boundary rejects non-GET REST requests, request bodies, connector mutations,
and legacy write launchers before venue request construction.

## Evidence and integrity

All four hashes referenced by
[`A0_CREDENTIAL_SCOPE_EXCEPTION.json`](A0_CREDENTIAL_SCOPE_EXCEPTION.json)
match the files at the frozen commit:

| Artifact | SHA-256 | Result |
|---|---|---|
| Demo runtime conformance | `4c8a72a3189c7428ac2672f59b13b4b1690aa144e6890ff2d692874057ea1e1b` | Match |
| Production runtime conformance | `d9b809bef661d338ffeed8a4311507ada6601b2cbb7bd39d2633368030266cf2` | Match |
| Write-surface audit | `7a3ac6d5903135f02cf52abd53f984f71a3394fdaae63de2854965825c8a09e7` | Match |
| Idempotency validation | `ec97c0eb8f1c394e74324d33e85aa5eba8dea560a9445fb1aa0fb0135b1ba8e8` | Match |

The exception itself hashes to
`5617e537369ef075dc494b2ed506c1a740568c4aa7163aec3ad66170792d0ba7`;
the idempotency contract hashes to
`bd8585cc87f8989c9310cc4813a4739c7020bef559e1b50f52041c0f217b4401`.

The private demo manifest hash matches its committed reference, all 14 raw
files match their manifest hashes, its run directory is `0700`, and every raw
file is `0600`. The production manifest also matches, with all eight raw files
matching, a `0700` run directory, and `0600` files. Both capture trees are
covered by the repository's `.openclaw/` ignore rule. No private payload was
copied into this review.

The frozen revision and committed hashes were checked with:

```bash
git show -s --format='%H %T %cI %s' 14246344

sha256sum \
  docs/project-plan/alpha-rebuild/A0_CREDENTIAL_SCOPE_EXCEPTION.json \
  docs/project-plan/alpha-rebuild/A0_KALSHI_V2_RUNTIME_CONFORMANCE.json \
  docs/project-plan/alpha-rebuild/A0_KALSHI_V2_PRODUCTION_RUNTIME_CONFORMANCE.json \
  docs/project-plan/alpha-rebuild/A0_WRITE_SURFACE_AUDIT.json \
  docs/project-plan/alpha-rebuild/A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json \
  docs/project-plan/alpha-rebuild/A0_IDEMPOTENCY_AND_RETRY_VALIDATION.json \
  src/prism_kalshi_live/connectors/kalshi_rest.py \
  scripts/alpha_rebuild/probe_kalshi_v2_readonly_runtime.py \
  src/prism_kalshi_live/connectors/kalshi_ws_readonly.py
```

The first command returned the commit/tree/time/subject recorded above. The
second returned the hashes in the table and machine-readable review, with no
mismatch.

The exact private-capture verifier was:

```bash
python3 - <<'PY'
import hashlib
import json
import stat
from pathlib import Path

specs = [
    (
        "demo",
        Path(".openclaw/alpha-rebuild/kalshi-runtime/20260905T014740.116089Z-7ba27035/manifest.json"),
        "a4517b648da0d455f9fa0ac098e732161c84511d172b90d6665e7098aa16d8ca",
    ),
    (
        "production",
        Path(".openclaw/alpha-rebuild/kalshi-runtime-production/20260905T021658.848567Z-e2625148/manifest.json"),
        "48ff6a93449fcb3c4b2ada087b65cca54fc5e949a62a38bfb7bf742eb544b07f",
    ),
]
for label, manifest_path, expected_manifest_sha in specs:
    manifest_bytes = manifest_path.read_bytes()
    manifest = json.loads(manifest_bytes)
    mismatches = []
    bad_modes = []
    for capture in manifest["captures"]:
        raw_path = Path(capture["raw_payload_ref"])
        if hashlib.sha256(raw_path.read_bytes()).hexdigest() != capture["raw_file_sha256"]:
            mismatches.append(capture["capture_id"])
        if stat.S_IMODE(raw_path.stat().st_mode) != 0o600:
            bad_modes.append(capture["capture_id"])
    print(
        label,
        f"manifest_sha_match={hashlib.sha256(manifest_bytes).hexdigest() == expected_manifest_sha}",
        f"capture_count={len(manifest['captures'])}",
        f"raw_hash_mismatches={len(mismatches)}",
        f"bad_file_modes={len(bad_modes)}",
        f"run_dir_mode={stat.S_IMODE(manifest_path.parent.stat().st_mode):04o}",
    )
PY
```

It exited `0` with:

```text
demo manifest_sha_match=True capture_count=14 raw_hash_mismatches=0 bad_file_modes=0 run_dir_mode=0700
production manifest_sha_match=True capture_count=8 raw_hash_mismatches=0 bad_file_modes=0 run_dir_mode=0700
```

One lineage limit is material: the demo WebSocket capture records source hash
`31eb6aedc996c4bf47384b15db4bac456ce923b90c36ff0cb43be918350242d6`,
while the frozen WebSocket source hashes to
`866c56f842af06d5f3c19faae70d10f98c144182591030eb32f32ce69e0f8b56`.
The demo capture is accepted as historical integration evidence, not as proof
that the frozen source has passed a production WebSocket session. The later
production artifact binds to the frozen hash and truthfully records failure.

## Offline verification

Credentials were removed from every validator/test process. The exact commands
and results were:

```bash
env -u KALSHI_KEY_ID -u KALSHI_PRIVATE_KEY_PATH \
  -u KALSHI_DEMO_API_KEY_ID -u KALSHI_DEMO_PRIVATE_KEY_PATH \
  -u KALSHI_BEARER_TOKEN PYTHONDONTWRITEBYTECODE=1 \
  python3 scripts/alpha_rebuild/validate_scope_exception.py \
  --out /tmp/prism-a0-review.wAdCdH/scope-validation.json
```

Exit `0`: `PASS`, zero errors, and the exception hash matched.

```bash
env -u KALSHI_KEY_ID -u KALSHI_PRIVATE_KEY_PATH \
  -u KALSHI_DEMO_API_KEY_ID -u KALSHI_DEMO_PRIVATE_KEY_PATH \
  -u KALSHI_BEARER_TOKEN PYTHONDONTWRITEBYTECODE=1 \
  python3 scripts/alpha_rebuild/validate_idempotency_contract.py
```

Exit `0`: `PASS`, eight scenarios, zero errors,
`live_mutation_validation=NOT_RUN_NO_AUTHORITY`, and no promotion effect.

```bash
env -u KALSHI_KEY_ID -u KALSHI_PRIVATE_KEY_PATH \
  -u KALSHI_DEMO_API_KEY_ID -u KALSHI_DEMO_PRIVATE_KEY_PATH \
  -u KALSHI_BEARER_TOKEN PYTHONDONTWRITEBYTECODE=1 \
  python3 scripts/alpha_rebuild/validate_kalshi_v2_readonly_contract.py --check
```

Exit `0`: `PASS`, ten fixtures across ten endpoint shapes, zero failures.

```bash
env -u KALSHI_KEY_ID -u KALSHI_PRIVATE_KEY_PATH \
  -u KALSHI_DEMO_API_KEY_ID -u KALSHI_DEMO_PRIVATE_KEY_PATH \
  -u KALSHI_BEARER_TOKEN PYTHONDONTWRITEBYTECODE=1 \
  python3 scripts/alpha_rebuild/audit_write_surface.py --check
```

Exit `0`: `PASS` at the frozen commit; 265 Python files scanned, zero
findings, zero relay edges, and all three retained mutation definitions were
retired stubs.

```bash
env -u KALSHI_KEY_ID -u KALSHI_PRIVATE_KEY_PATH \
  -u KALSHI_DEMO_API_KEY_ID -u KALSHI_DEMO_PRIVATE_KEY_PATH \
  -u KALSHI_BEARER_TOKEN PYTHONDONTWRITEBYTECODE=1 \
  python3 -m unittest -v \
  tests/test_alpha_rebuild_scope_exception.py \
  tests/test_alpha_rebuild_write_surface.py \
  tests/test_alpha_rebuild_idempotency.py \
  tests/test_kalshi_runtime_readonly_boundaries.py \
  tests/test_kalshi_v2_readonly_conformance.py \
  tests/test_kalshi_live_connector.py \
  tests/test_kalshi_order_endpoint_paths.py \
  tests/test_prism_execution_bypass_audit.py
```

Exit `0`: 27 tests passed.

```bash
env -u KALSHI_KEY_ID -u KALSHI_PRIVATE_KEY_PATH \
  -u KALSHI_DEMO_API_KEY_ID -u KALSHI_DEMO_PRIVATE_KEY_PATH \
  -u KALSHI_BEARER_TOKEN PYTHONDONTWRITEBYTECODE=1 \
  PYTHONPATH=/tmp/prism-alpha-rebuild-deps \
  python3 -m unittest discover -s tests
```

Exit `0`: all 95 tests passed.

## Findings and restrictions

The demo evidence supports authenticated read compatibility, pagination,
order/fill reconciliation, fee parsing, and a historical public orderbook
subscription. The production evidence supports public REST market, book,
trade, and status capture plus redacted `401` evidence. The harmless `404`
case also passed. Mocked `429` retry behavior is tested, but live `429`,
`Retry-After`, and `5xx` behavior are not proven; in A1 those conditions must
produce visible data-quality gaps and fail closed.

The following restrictions are part of this verdict:

1. A1 production public REST clients must use `use_auth=False`; the demo
   read/write credential must not be sent or relied upon for public collection.
2. A1 must not depend on production WebSocket data until a successful capture
   against the then-frozen source is independently reviewed.
3. Balance, orders, fills, positions, API-key listings, private user channels,
   and all other account state are excluded from A1-eligible evidence under
   this exception.
4. A1 must enforce the published point-in-time contract: source and arrival
   timestamps, immutable partitions, hashes, coverage, freshness,
   completeness, clock/source ambiguity checks, and resolution linkage.
5. Every REST verb other than `GET`, every request body, every order command,
   and all creation, amendment, decrease, and cancellation behavior remain
   prohibited.
6. A new independent review is mandatory before A6, any private production
   account compatibility claim, any operational WebSocket parity claim, or any
   proposed mutation.

## Invalidation triggers

This verdict is invalid immediately if the user revokes the exception; a
reviewed artifact or private-manifest hash changes; an A1 public client enables
authentication; the REST or WebSocket allowlists expand; a retired mutation
stub or launcher changes; private capture permissions or Git exclusion fail;
private account state is admitted into the A1 cohort; or the program proposes
A6, demo/production mutation, capital use, strategy promotion, or a pilot.

The machine-readable decision, including all reviewed hashes and gate effects,
is in [`A0_INDEPENDENT_REVIEW.json`](A0_INDEPENDENT_REVIEW.json).
