# Phase 14 Repo-Standardization Decision Report

## Binding Decisions
1. **Canonical-first path model**: in-scope artifacts are classified as canonical or alias symlink only.
2. **No duplicate active primaries**: duplicate active artifacts must resolve to a canonical target via symlink aliasing.
3. **Repo-native paths only**: active code/docs must avoid host-specific absolute paths for operational references.
4. **Traceable migration law**: every renamed/migrated active artifact must preserve backward resolution through alias + register entry.
5. **Governance output locality**: all Phase 14 outputs remain under `Governance/Phase14/`.

## Implementation Status
- Canonical classification: complete for all in-scope artifacts.
- Supersession traceability: complete and machine-verifiable.
- Path/dependency audit: completed and published.
- Active path policy: enforced through audit findings and canonical register.
