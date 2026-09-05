# A0.2 — production read-only runtime probe

**Assessment time:** 2026-09-05T02:16:58Z

**Verdict:** **PRODUCTION PUBLIC READ PASS / PROTECTED ACCOUNT AUTH FAIL / ZERO MUTATIONS**

The existing demo read/write credential was exercised against the production
host only through the repository's GET/subscription-only clients under direct
user authority. This did not make the credential least-privileged and did not
establish production account compatibility.

## Results

| Surface | Result | Interpretation |
|---|---|---|
| Production exchange status | **PASS** | Public GET reached the official production host |
| Open-market pagination | **PASS** | Two pages and four market payloads were captured |
| Selected market order book | **PASS** | Public order-book payload was captured |
| Selected market trades | **PASS** | Public trade query succeeded with zero rows for the selected ticker |
| Exchange user-data timestamp | **PASS** | Endpoint responded, but this alone does not prove protected account authorization |
| Balance, orders, fills, positions | **FAIL — HTTP 401** | The credential does not authorize production portfolio access |
| API-key listing | **FAIL — HTTP 401** | Production scope could not be enumerated |
| Production WebSocket subscription | **FAIL** | Authenticated subscription did not establish production parity |
| Venue mutations | **ZERO** | REST allowed only `GET`; WebSocket allowed only `subscribe` |

The protected `401` responses add a redacted authentication-error case to the
runtime taxonomy. The earlier harmless public missing endpoint remains the
`404` case. Deliberate throttling and server faults were not induced; `429`,
`Retry-After`, and `5xx` behavior remain offline-contract or naturally captured
evidence until a later operational review.

## Gate effect

The machine-readable runtime report correctly remains `NO_GO` under the
original strict credential and production-account gates. The separate
[`A0_CREDENTIAL_SCOPE_EXCEPTION.json`](A0_CREDENTIAL_SCOPE_EXCEPTION.json)
records the user's narrow decision to waive—not pass—the venue least-privilege
condition for A1 public read-only data collection. An independent A0 review is
still required before that research-path exception can take effect.

This probe cannot support a production account, shadow, execution, alpha, or
pilot claim. Its redacted evidence is in
[`A0_KALSHI_V2_PRODUCTION_RUNTIME_CONFORMANCE.json`](A0_KALSHI_V2_PRODUCTION_RUNTIME_CONFORMANCE.json);
raw payloads remain mode-protected below the git-ignored `.openclaw` boundary.
