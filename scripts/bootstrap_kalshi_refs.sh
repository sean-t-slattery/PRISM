#!/usr/bin/env bash
set -euo pipefail

# Clone/update Kalshi GitHub org repos as local reference material.
# - clones go into: external/kalshi_org/<repo>/   (gitignored)
# - lockfile:       external/kalshi_org/KALSHI_REFS.lock (tracked)
#
# No credentials/tokens are used or stored.

ORG="Kalshi"
BASE_DIR="external/kalshi_org"
LOCKFILE="${BASE_DIR}/KALSHI_REFS.lock"

SHALLOW=1
UPDATE=0
PIN=0
OFFLINE=0

usage() {
  cat <<EOF
Usage: $0 [--shallow|--no-shallow] [--update] [--pin] [--offline]

  --shallow       Shallow clone (depth=1). Default: on
  --no-shallow    Full clone
  --update        If repo exists, fetch/pull latest
  --pin           Record commit SHAs to ${LOCKFILE}
  --offline       Do not call network or git remotes; create directories and
                  (if --pin) write lock entries with sha="UNCLONED".

Notes:
- Repos are reference-only and must not be imported by runtime code.
- If GitHub API is reachable, repo list is discovered dynamically.
  Otherwise a small static fallback list is used.
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --shallow) SHALLOW=1; shift ;;
    --no-shallow) SHALLOW=0; shift ;;
    --update) UPDATE=1; shift ;;
    --pin) PIN=1; shift ;;
    --offline) OFFLINE=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown arg: $1"; usage; exit 2 ;;
  esac
done

mkdir -p "$BASE_DIR"

# Discover repos using public GitHub API (no token). Fallback to a static list.
discover_repos() {
  if [[ "$OFFLINE" -eq 1 ]]; then
    echo "kalshi-starter-code-python tools-and-analysis"
    return
  fi

  if command -v curl >/dev/null 2>&1; then
    # GitHub API pagination (best-effort). Rate limits may apply.
    local page=1
    local names=""
    while true; do
      local url="https://api.github.com/orgs/${ORG}/repos?per_page=100&page=${page}"
      local resp
      resp=$(curl -fsSL "$url" 2>/dev/null || true)
      if [[ -z "$resp" ]]; then
        break
      fi
      # Extract "name" fields; no jq dependency.
      local page_names
      page_names=$(echo "$resp" | sed -n 's/^[[:space:]]*"name": "\([^"]*\)",/\1/p')
      if [[ -z "$page_names" ]]; then
        break
      fi
      names+=" ${page_names}"
      # Stop if less than 100 entries (heuristic)
      local count
      count=$(echo "$page_names" | wc -w | tr -d ' ')
      if [[ "$count" -lt 100 ]]; then
        break
      fi
      page=$((page+1))
    done

    if [[ -n "$names" ]]; then
      echo "$names" | tr ' ' '\n' | sed '/^$/d' | sort -u
      return
    fi
  fi

  # Fallback list (kept short on purpose; script still works offline).
  echo "kalshi-starter-code-python tools-and-analysis"
}

clone_or_update() {
  local repo="$1"
  local url="https://github.com/${ORG}/${repo}.git"
  local dst="${BASE_DIR}/${repo}"

  if [[ "$OFFLINE" -eq 1 ]]; then
    mkdir -p "$dst"
    return
  fi

  if [[ -d "$dst/.git" ]]; then
    if [[ "$UPDATE" -eq 1 ]]; then
      (cd "$dst" && git fetch --all --tags --prune)
      # Keep local branch aligned to origin default if possible.
      (cd "$dst" && git pull --ff-only || true)
    fi
  else
    if [[ "$SHALLOW" -eq 1 ]]; then
      git clone --depth 1 "$url" "$dst"
    else
      git clone "$url" "$dst"
    fi
  fi
}

pin_lockfile() {
  local repo="$1"
  local url="https://github.com/${ORG}/${repo}.git"
  local dst="${BASE_DIR}/${repo}"
  local sha="UNCLONED"
  local date
  date=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

  if [[ "$OFFLINE" -eq 0 ]] && [[ -d "$dst/.git" ]]; then
    sha=$(cd "$dst" && git rev-parse HEAD)
  fi

  mkdir -p "$BASE_DIR"
  # Append JSONL entry.
  printf '{"repo":"%s","url":"%s","sha":"%s","cloned_at":"%s"}\n' "$repo" "$url" "$sha" "$date" >> "$LOCKFILE"
}

repos=$(discover_repos)

# Normalize to words
for repo in $repos; do
  clone_or_update "$repo"
  if [[ "$PIN" -eq 1 ]]; then
    # Start a fresh lockfile on each pin run for reproducibility.
    :
  fi
done

if [[ "$PIN" -eq 1 ]]; then
  # Reset lockfile header then write entries.
  cat > "$LOCKFILE" <<'HDR'
# KALSHI_REFS.lock
#
# Tracks the exact commits of locally cloned Kalshi org repositories.
# The clones themselves live under external/kalshi_org/<repo>/ and are gitignored.
#
# Format: one JSON object per line.
HDR

  for repo in $repos; do
    pin_lockfile "$repo"
  done
fi

echo "Kalshi reference repos ready under ${BASE_DIR}/"
if [[ "$PIN" -eq 1 ]]; then
  echo "Pinned refs written to ${LOCKFILE}"
fi
