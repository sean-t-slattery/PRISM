# KALSHI_DEMO_SECRET_HANDLING_NOTE

## Key ingestion policy
- Source private key was ingested from attached operator file into local runtime path under `.secrets/`.
- Key file is untracked and permission-restricted (`chmod 600`).
- Raw private key content is not printed in logs, artifacts, or committed files.

## Runtime secret path pattern
- Local secret file: `.secrets/kalshi_demo_private_key.pem` (git-ignored)
- Local env file: `.secrets/kalshi_demo.env` (git-ignored)

## Git protection
- `.gitignore` now includes `.secrets/`, `*.pem`, `*.key`, and local env-only patterns.

## Guardrail
If any secret-bearing value appears in tracked files, stop and rotate credentials.
