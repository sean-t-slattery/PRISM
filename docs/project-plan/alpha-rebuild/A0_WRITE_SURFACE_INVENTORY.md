# A0.1 — Complete legacy-surface inventory procedure

The exact inventory is generated from the checked-out repository rather than
maintained as a hand-edited list. This prevents a newly discovered historical
run from escaping a static document.

```bash
python3 scripts/alpha_rebuild/build_a0_inventory.py \
  --out docs/project-plan/alpha-rebuild/A0_WRITE_SURFACE_INVENTORY.json
```

The current machine-readable result is
[`A0_WRITE_SURFACE_INVENTORY.json`](A0_WRITE_SURFACE_INVENTORY.json).

At the alpha-rebuild baseline, the command classifies **138** matching
`runs/kalshi-demo*`, `runs/kalshi-prod*`, or
`runs/prism-overhaul-real-demo*` directories as
`HISTORICAL_ONLY_NO_ALPHA_OR_READINESS_CLAIM`.

The inventory also records all seven retired launchers, the three retained
fail-closed connector method names, legacy environment switches that can no
longer enable a mutation, and read-only/test-only scripts. The accompanying
unit test checks that every matching run directory is represented and receives
the historical-only disposition.

This inventory does not delete historical artifacts. It makes their
non-promoting status mechanically inspectable.
