# VERSIONING_AND_PROMOTION_POLICY (Artifacts, Schemas, and Promotion Gates)

**Status:** DRAFT

This policy defines how PRISM live-test and discovery artifacts are **versioned**, how they are **promoted** from experimental to frozen references, and what gates are required for auditability.

---

## 1) Scope
Applies to:
- director boundary schemas (`src/prism_director/boundary/schemas.py`)
- routed message contracts (allow-list + size limits)
- run artifacts under `runs/<run_id>/…`
- research-exported artifacts referenced by `FrozenArtifact`

---

## 2) Artifact identity model

### 2.1 Run identity
- `run_id` is a **globally unique** identifier (recommended UTC timestamp `YYYYMMDDTHHMMSSZ`).
- A run directory is immutable once published.

### 2.2 Frozen artifact identity
A frozen artifact MUST be referenced only via:
- `artifact_id` (string; stable name)
- `checksum` (string; content hash)
- `created_at` (string)
- `description` (string)

This is the enforced payload shape of `FrozenArtifact`.

---

## 3) Schema versioning

### 3.1 Message schema versions
- Message schema versions live in `SCHEMA_VERSIONS` within `src/prism_director/boundary/schemas.py`.
- Any backwards-incompatible change MUST bump the corresponding schema version.

### 3.2 Artifact schema coupling
- `runs/<run_id>/live_kalshi/summary.json` MUST snapshot `schema_versions` used in that run.
- This snapshot is the primary mechanism to interpret historical artifacts.

---

## 4) Promotion stages

### Stage A — Draft (local / exploratory)
- Used for development and mock-first tests.
- May change quickly; not admissible as “stable” references.

### Stage B — Candidate (reviewable)
Requirements:
- successful mock-first run with complete artifacts per `ARTIFACT_SCHEMA.md`
- isolation policy verified (no forbidden routes)
- redaction verified (no secret keys in artifacts)
- reproducible selection for discovery runs (selected set recomputable from artifacts)

### Stage C — Frozen (referenceable)
A candidate becomes frozen when:
- `artifact_id` assigned
- `checksum` computed and recorded
- stored in an append-only location
- referenced only via `FrozenArtifact` in live workflows

Frozen artifacts MUST NOT be overwritten. Changes require a new `artifact_id` or new checksum with explicit version bump.

---

## 5) Gates (minimum)

### 5.1 Isolation gate (hard)
- Only routes declared in `src/prism_director/workflows/registry.py` are allowed.
- Direct PRISM-kalshi ↔ PRISM-research communication is forbidden.

### 5.2 Redaction gate (hard)
- Any JSON/JSONL artifact containing keys matching `/token|api[_-]?key|secret|cookie/i` with non-`[REDACTED]` values is a promotion blocker.

### 5.3 Completeness gate (hard)
- Required files for the workflow must exist (see `ARTIFACT_SCHEMA.md`).

### 5.4 Reproducibility gate (Stage 2 discovery)
- The scoring inputs and thresholds used MUST be captured so that `selected_market_ids` can be re-derived from artifacts.

---

## 6) Change management
- Changes to routing policy, schemas, or redaction rules require:
  - explicit diff
  - version bump where applicable
  - note in run artifacts via `git_commit` and `created_at`

---

## 7) Non-compliance
If a run fails any hard gate, it:
- MUST be treated as invalid evidence
- MUST NOT be promoted
- MAY be retained for debugging, but must be clearly labeled as non-auditable
