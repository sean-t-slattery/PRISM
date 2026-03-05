# Kalshi reference material (local clones)

We keep **local clones** of the public Kalshi GitHub org repositories as **reference-only** material for API usage patterns, market data workflows, and community analysis code.

## Why clones (and not vendoring)

- We want agents and developers to be able to **open/read upstream code**.
- We **must not** vendor/commit third-party repositories into PRISM.
- Reproducibility is provided by a **lockfile of commit SHAs**, not by vendoring.

## Where it lives

- Clones (gitignored): `external/kalshi_org/<repo_name>/`
- Lockfile (tracked): `external/kalshi_org/KALSHI_REFS.lock`

## Bootstrap

From repo root:

```bash
./scripts/bootstrap_kalshi_refs.sh --pin --update
```

Notes:
- Uses **public HTTPS** cloning only.
- Stores **no tokens**.
- `--shallow` is default (depth=1).
- If you’re offline (or CI has no network), you can still create the directory structure and lockfile placeholders:

```bash
./scripts/bootstrap_kalshi_refs.sh --offline --pin
```

## Which repos

The bootstrap script attempts to discover all repos from the Kalshi GitHub org via the public GitHub API. If discovery fails, it falls back to a minimal set.

Most relevant for PRISM live workflows:
- **kalshi-starter-code-python** (API/client examples)
- **tools-and-analysis** (analysis / workflows)

## How we used these external refs (no vendoring)

We consult the upstream repos under `external/kalshi_org/` to understand API shapes and streaming patterns, but:

- we do **not** vendor or commit their code
- we do **not** import from `external/kalshi_org/` at runtime

## Safety / isolation

These clones are **reference-only**. Runtime code must not import from `external/kalshi_org/`.
