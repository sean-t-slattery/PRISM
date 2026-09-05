# A1 Independent Review — Candidate Capture R1

**Review target:** repository commit `7a5cadc8`, candidate pointer
[`A1_CANDIDATE_CAPTURE.json`](A1_CANDIDATE_CAPTURE.json), and its referenced
immutable manifest and partition.

**Reviewer scope:** an evaluator separate from the capture author. This review
was offline only: it neither authenticated to a venue, requested fresh venue
data, modified the candidate raw capture, nor invoked an order mutation.

**Verdict: REVISE**

The candidate **passes A1 capture-quality review**. Its immutable mechanics,
code lineage, artifact hashes, recomputed counts, and read-only transport
boundary are consistent with the record. It does **not** pass the A1 exit:
none of the six contracts has a provenance-backed resolved label. Therefore
this review does not promote A1, A2+, a model, economic viability, shadow
operations, or trading.

## Evidence checked

| Check | Independent result |
|---|---|
| Target content | The reviewed pointer, spec, code, manifest, and partition paths match `7a5cadc8`; unrelated concurrent worktree changes were excluded. |
| Pointer / manifest binding | Pointer hash and independently computed manifest SHA-256 both equal `d40998d96bca24ff26470c5bda2ff504ee9ea81892de2209dcead54d9352ee6a`. |
| Code lineage | The manifest records clean capture start and code revision `9720add47baf27f133a6f8f59d7c1159da1e855f`. All four required source-file hashes match `git show <revision>:<path>`; those files are unchanged between that revision and `7a5cadc8`. |
| Artifact / raw integrity | All 2,358 manifest-listed artifacts independently rehashed successfully; no artifact or raw-payload hash mismatch. |
| Request boundary | The manifest records 2,354 successful `GET` requests only. The source configures `use_auth=False`, and the verified REST client refuses a non-GET method or body before constructing transport. |
| Mutation boundary | The capture code invokes only `list_markets`, `get_orderbook`, and `get_trades`; the client’s `create_order`, `cancel_order`, and `decrease_order` paths are fail-closed stubs. No mutation record exists. |
| Recomputed capture quality | 181 snapshots × 6 markets produced 1,086 unique quote records; 3,245 unique canonical records consist of 1,086 quotes, 1,086 books, 1,067 trades, and 6 lifecycle records. The expected request formula is `1 + 181 × (1 + 2 × 6) = 2,354`. There are zero request failures, duplicate record IDs, event-contract violations, crossed quotes, and hash failures; 543/1,086 quotes are two-sided. |
| Duration and scope | Collection ran from `2026-09-05T19:09:01.152784Z` to `2026-09-05T19:29:05.973272Z`: 1,204.820488 seconds. All six quote records belong to `KXHIGHNY-26SEP05`. |
| Resolution linkage / A1 exit | `RESOLUTION_LINKAGE.json` records all six markets as `active` at capture end, each with null label, source, and timestamp. Recomputed resolved fraction is `0.0`; the stored and recomputed A1 exit gate are both `NO_GO` with `resolution_linkage_incomplete`. |

## Decision

### A1 capture-quality: PASS

The candidate meets the frozen V3 capture mechanics and the seed-quality
thresholds. The evidence is suitable to preserve as a label-pending,
point-in-time public-data candidate. This is a data-lineage finding only.

### A1 exit: NO-GO

The frozen spec requires a fully resolved cohort, source and timestamp for
each label, and independent review. This reviewer can attest only to the
unlabelled candidate in this record. A later label append or combined manifest
is a new cohort state and requires a fresh independent review of the combined
artifact before the A1 exit may be marked passed.

## Limits and conflicts

- No settlement labels exist in the reviewed partition; this is the material
  required revision, not a clerical omission.
- Quote and book observations use declared client-receipt arrival time because
  the REST responses do not expose a venue snapshot timestamp. This supports
  the stated as-of surrogate but not sub-request ordering claims.
- Hash verification establishes repository-file integrity, not independent
  proof of what the venue served at capture time. The no-auth/no-mutation
  conclusion is supported by the captured request log and verified code path,
  not a network packet capture.
- This is one six-contract weather event over about twenty minutes. It is not
  an eligible evaluation cohort, a market-price benchmark, an economic-edge
  estimate, or execution evidence.
- Focused A1 verification passed. The full test discovery was also attempted:
  101 tests ran, but two modules could not import `cryptography` and `numpy`
  in the evaluator’s available Python environments. That environment issue
  does not affect the focused A1 test or the standard-library offline
  validator, but it prevents this reviewer from attesting a green full suite.

## Command lineage

All commands below ran from `/repo/prism/PRISM` against the target paths.

```text
git show --stat --oneline 7a5cadc8
git show 7a5cadc8:docs/project-plan/alpha-rebuild/A1_CANDIDATE_CAPTURE.json
git show 7a5cadc8:docs/project-plan/alpha-rebuild/A1_CAPTURE_SPEC_V3.json
python3 scripts/alpha_rebuild/validate_a1_partition.py --manifest data/alpha_rebuild/a1/source=kalshi_public/date=2026-09-05/partition=20260905T190901.152807Z-ab6e1893/AS_OF_VIEW_MANIFEST.json
python3 -m unittest tests.test_alpha_rebuild_a1_capture
python3 -c '<manual SHA-256 rehash of every manifest artifact and every source file at manifest code_revision>'
git cat-file -e 9720add47baf27f133a6f8f59d7c1159da1e855f^{commit}
git merge-base --is-ancestor 9720add47baf27f133a6f8f59d7c1159da1e855f 7a5cadc8
git diff --quiet 9720add47baf27f133a6f8f59d7c1159da1e855f -- <four required source files>
git diff --quiet 7a5cadc8 -- <reviewed pointer/spec/code/partition paths>
python3 -m unittest discover -s tests
/tmp/prism-test-venv/bin/python -m unittest discover -s tests
```

The first validator returned `PASS` with 2,358 artifacts and no errors; the
focused suite ran seven tests and passed. Both full-discovery attempts had the
same two dependency import errors described above.

## Promotion effect and required follow-up

`NO PROMOTION.` Keep A1 as label-pending. After the markets settle, acquire
labels only with source URL/identity, authoritative source timestamp, capture
arrival timestamp, and a new immutable combined manifest and quality report.
Then rerun the partition validation and request a new independent review of
that labelled artifact. No A2.0 work, economic inference, pilot, or order
path is authorized by this review.
