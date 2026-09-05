# A0.2 — Kalshi V2 read-only runtime conformance report

**Assessment time:** 2026-09-05T01:47:42Z
**Environment exercised:** demo authentication plus unauthenticated production
host reachability
**Verdict:** **PARTIAL RUNTIME PASS / A0.2 REMAINS NO-GO**

Machine-readable evidence:
[`A0_KALSHI_V2_RUNTIME_CONFORMANCE.json`](A0_KALSHI_V2_RUNTIME_CONFORMANCE.json)

## Safety boundary

The probe issued only documented `GET` requests. Its one WebSocket application
message was an ephemeral `subscribe` command for the public
`orderbook_delta` channel. It made zero order-create, amend, decrease, cancel,
or account-change calls. The connector's mutation methods remain retired and
fail closed before URL or network construction.

The connector now also refuses to send authentication headers to a non-Kalshi
host, an insecure URL, or a base path other than `/trade-api/v2`. Public host
checks use an explicit `use_auth=False` client so credentials cannot follow a
cross-environment compatibility probe.

## Evidence obtained

| Area | Result | Evidence |
|---|---|---|
| Configured shared demo REST host | **PASS** | TLS-verified public and authenticated GETs succeeded |
| Recommended dedicated demo REST host | **PASS** | Authenticated user-data timestamp GET succeeded |
| Production public REST host | **PASS, REACHABILITY ONLY** | Unauthenticated exchange-status GET succeeded; no production account assertion |
| Signing and authentication | **PASS FOR DEMO** | Key-id/RSA-PSS authentication succeeded with query-free signed paths |
| Account order/fill join | **PASS FOR CAPTURED DEMO HISTORY** | 154 orders and 219 fills; all 154 fill-bearing order IDs matched; no fill-count mismatches |
| Fee field parse | **PASS FOR CAPTURED FILLS** | Every captured fill exposed a parseable `fee_cost` |
| Orders/fills/positions pagination | **PASS FOR CAPTURED ACCOUNT** | Each endpoint ended with an empty cursor within the bounded run |
| WebSocket handshake and subscription | **PASS FOR DEMO** | Dedicated WSS host negotiated TLS 1.3, acknowledged the subscription, and returned an orderbook snapshot |
| Public error contract | **PASS FOR BOUNDED CASE** | A credential-free GET to a nonexistent endpoint returned a redacted HTTP 404 through the connector error boundary |
| Retry/idempotency recovery contract | **OFFLINE PASS / LIVE MUTATION UNTESTED** | Eight frozen acknowledged/rejected/ambiguous/unsent scenarios allow only reads, halt, manual review, or a fresh external gate; no branch permits automatic mutation |
| Active credential scope | **FAIL — OVERPRIVILEGED** | The active key advertises both `read` and `write`, not read-only scope |
| Authenticated production lifecycle | **NOT RUN** | No production-scoped read-only credential was available |

The market pagination probe deliberately fetched only two pages. The second
cursor advanced successfully and another cursor remained; this demonstrates
the cursor request shape, not complete market enumeration.

## Raw-data handling and lineage

Account values, API-key identifiers, order IDs, fill IDs, market tickers, and
raw WebSocket payloads are absent from the reviewable JSON report. The report
contains only field names, counts, timestamps, hashes, and hashed identifiers.
Automated checks confirmed that neither the configured key ID/path nor any API
key returned by the account endpoint appears in the report.

Raw responses are write-once local evidence under the git-ignored `.openclaw`
directory with directory mode `0700` and file mode `0600`. The current private
manifest is:

```text
.openclaw/alpha-rebuild/kalshi-runtime/20260905T014740.116089Z-7ba27035/manifest.json
sha256 a4517b648da0d455f9fa0ac098e732161c84511d172b90d6665e7098aa16d8ca
```

This private capture is A0 integration evidence only. It is not an A1 cohort,
training data, an alpha result, a shadow run, or a pilot-readiness claim.

## Remaining release conditions

1. Provision and explicitly approve a read-only-scoped credential. The current
   key's write scope prevents least-privilege acceptance even though this code
   path cannot emit a mutation.
2. Run the same authenticated lifecycle checks with a production-scoped
   read-only credential before claiming production parity.
3. Independently review
   [`A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json`](A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json).
   Its [machine-readable validation](A0_IDEMPOTENCY_AND_RETRY_VALIDATION.json)
   shows that all eight offline scenarios pass and remain fail-closed; live mutation
   behavior is out of scope before the later explicitly authorized pilot gate.
4. Extend error taxonomy before operational promotion: the public 404 boundary
   passed, but authentication, throttling/`Retry-After`, and server-error cases
   were not deliberately triggered.
5. Preserve the current API/documentation snapshot and rerun on any host,
   schema, signing, timestamp, fee, or WebSocket contract change.

Only after those conditions receive independent review may A0.2 exit and A1
begin collecting an eligible point-in-time cohort.

## Reproduction command

```bash
python3 scripts/alpha_rebuild/probe_kalshi_v2_readonly_runtime.py \
  --acknowledge-read-only \
  --out docs/project-plan/alpha-rebuild/A0_KALSHI_V2_RUNTIME_CONFORMANCE.json
```

The command exits nonzero while the A0.2 gate remains a NO-GO; a nonzero exit
therefore reflects the evidence verdict rather than a failed capture.
