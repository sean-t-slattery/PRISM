# A0.2 credential-scope exception

**Recorded:** 2026-09-05T02:18:31Z

**Decision:** `APPROVED_USER_EXCEPTION_FOR_A1_RESEARCH_ONLY`

The installed credential truthfully remains overprivileged: its demo account
listing advertises both `read` and `write`. The venue least-privilege test is
therefore **waived, not passed**. Direct user authority permits the credential
to be used only through the repository's application-enforced read-only
surfaces so that A0.2 can be independently adjudicated for entry into A1.

The same credential was tried against production using GET requests only.
Public REST and the exchange user-data timestamp responded, but portfolio,
orders, fills, positions, and API-key listing returned `401`; production
WebSocket authentication also failed. This is evidence of an environment-bound
credential, not production account parity.

## Compensating controls

- REST is allowlisted to `GET` and rejects every other method before network
  construction.
- WebSocket use is allowlisted to the public `subscribe` command on
  `orderbook_delta`.
- Connector mutation methods and legacy launchers remain retired and fail
  closed; the static write-surface audit must remain green.
- Credentials may be sent only to official HTTPS Kalshi V2 hosts.
- Private captures stay in the git-ignored `.openclaw` boundary with `0700`
  directories and `0600` files; committed evidence is redacted.
- The venue-mutation limit is zero.

## Gate effect

After independent review, the exception may clear A0.2 only for an A1 public,
read-only data-foundation effort. It does not clear production account
compatibility, A6 shadow operations, A7/A8, alpha claims, strategy promotion,
capital allocation, or any demo/production mutation. A new review is mandatory
before A6 or any proposed write-path change.

The machine-readable authority, evidence hashes, invalidation triggers, and
scope are in
[`A0_CREDENTIAL_SCOPE_EXCEPTION.json`](A0_CREDENTIAL_SCOPE_EXCEPTION.json).
