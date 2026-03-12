# PHASE14_GOVERNANCE_SPEC.md

## 1. Authority and Enforcement
This document is hard law for Phase 14 governance closure and repository standardization.
No Phase 14 closure is valid unless all mandatory sections pass.

## 2. Operating Boundary
Mode: PAPER_ONLY. Live trading remains prohibited.

## 3. Scope
Migration cleanup, canonicalization, supersession controls, ambiguity elimination,
repo-native path enforcement, code/path audit, and self-explaining structure.

## 4. Implementation Requirement
Deliverables are required plus actual file/path rewires where ambiguity exists.
Docs-only closure is invalid.

## 5. Deliverable Contract (Exact Filenames)
Required under `Governance/Phase14/` unless explicitly noted:
1. `PHASE14_GOVERNANCE_CLOSURE_REPORT.md`
2. `PHASE14_CANONICAL_ARTIFACT_INDEX.csv`
3. `PHASE14_REPO_STANDARDIZATION_REPORT.md`
4. `PHASE14_SUPERSESSION_MATRIX.csv`
5. `PHASE14_PATH_DEPENDENCY_AUDIT.csv`
6. `PHASE14_RENAME_AND_MIGRATION_MAP.csv`
7. `PHASE14_REPO_CODE_INDEX_MASTER.csv`
8. `PHASE14_REPO_CODE_AUDIT_MASTER.md`
9. `PHASE14_DELEGATION_LEDGER.md`
10. Update `Governance/RUN_MANIFEST.md`
11. Update `Governance/SYSTEM_STATE.md`

## 6. Canonicalization Rules
Canonical artifacts are source-of-truth. Superseded duplicates must be converted to
explicit alias symlinks or retired with migration map entry.

## 7. Classification Enum (Mandatory)
All indexed artifacts must use one enum value:
- `CANONICAL_ACTIVE`
- `ALIAS_SYMLINK_ACTIVE`
- `SUPERSEDED_RETIRED`
- `DERIVED_EPHEMERAL`
- `REFERENCE_EXTERNAL`

## 8. Delegation Requirement
Minimum non-director effort: >=70% of executed work (by logged workstream effort share).
Ledger must quantify percentage split.

## 9. Repo-Native Path Enforcement
Operational paths must be repo-native/relative/module-resolved. Hard-coded host-absolute
paths are audit findings and must be listed.

## 10. Supersession and Migration Controls
Every superseded active artifact must appear in:
- supersession matrix (old->canonical)
- rename/migration map (action + compatibility method)

## 11. Code Index and Audit Requirement
A master index of repository code paths and a consolidated code-audit report are mandatory.
The audit must summarize path policy, dependency posture, and ambiguity risk.

## 12. Evidence Integrity
Generated tables must be reproducible from current filesystem state.

## 13. Closure Gate
Closure requires full pass against Sections 5, 7, 8, 9, 10, 11, 13, 14, 15.

## 14. Commit and Push Traceability
Closure report must include commit SHA and push confirmation status.

## 15. Final Validity Statement
Phase 14 closure is valid only if all required artifacts exist with exact names,
classification enum compliance is met, delegation threshold is met, and rewires are implemented.
