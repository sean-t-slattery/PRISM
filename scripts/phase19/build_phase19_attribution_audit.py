from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

PHASE19_FILES = [
    "scripts/phase19/state_store.py",
    "scripts/phase19/ledger.py",
    "scripts/phase19/position_book.py",
    "scripts/phase19/trade_fill_journal.py",
    "scripts/phase19/restart_resume.py",
    "scripts/phase19/reconcile.py",
    "scripts/phase19/run_phase19_state_reconcile.py",
]


def _git_log_rows(repo_root: Path, rel_path: str) -> List[Dict[str, str]]:
    try:
        out = subprocess.check_output(
            ["git", "log", "--follow", "--pretty=format:%H|%an|%ae|%ad", "--date=iso-strict", "--", rel_path],
            cwd=str(repo_root),
            text=True,
        )
    except subprocess.CalledProcessError:
        return []

    rows: List[Dict[str, str]] = []
    for line in out.splitlines():
        parts = line.split("|", 3)
        if len(parts) != 4:
            continue
        rows.append(
            {
                "commit": parts[0],
                "author_name": parts[1],
                "author_email": parts[2],
                "author_date": parts[3],
            }
        )
    return rows


def run(repo_root: Path, out_dir: Path) -> Dict[str, object]:
    generated_at = datetime.now(timezone.utc).isoformat()
    file_rows: List[Dict[str, object]] = []
    by_author = Counter()
    by_author_file_count = defaultdict(set)

    for rel in PHASE19_FILES:
        rows = _git_log_rows(repo_root, rel)
        if rows:
            latest = rows[0]
            earliest = rows[-1]
            for r in rows:
                author_key = f"{r['author_name']} <{r['author_email']}>"
                by_author[author_key] += 1
                by_author_file_count[author_key].add(rel)
            file_rows.append(
                {
                    "path": rel,
                    "commit_count": len(rows),
                    "latest_commit": latest["commit"],
                    "latest_author": latest["author_name"],
                    "latest_author_email": latest["author_email"],
                    "latest_author_date": latest["author_date"],
                    "earliest_commit": earliest["commit"],
                    "earliest_author": earliest["author_name"],
                    "earliest_author_email": earliest["author_email"],
                    "earliest_author_date": earliest["author_date"],
                }
            )
        else:
            file_rows.append(
                {
                    "path": rel,
                    "commit_count": 0,
                    "latest_commit": "",
                    "latest_author": "",
                    "latest_author_email": "",
                    "latest_author_date": "",
                    "earliest_commit": "",
                    "earliest_author": "",
                    "earliest_author_email": "",
                    "earliest_author_date": "",
                }
            )

    authors = [
        {
            "author": author,
            "commit_touches": by_author[author],
            "file_count": len(by_author_file_count[author]),
            "files": sorted(by_author_file_count[author]),
        }
        for author in sorted(by_author.keys())
    ]

    payload: Dict[str, object] = {
        "generated_at_utc": generated_at,
        "scope": "phase19_impl_files_git_log_follow",
        "files_scanned": PHASE19_FILES,
        "file_attribution": file_rows,
        "authors": authors,
        "limits": [
            "Git history attribution indicates repository commit authorship only.",
            "No claim of review approval, testing completeness, or production readiness.",
            "Co-authored changes are represented only as recorded in git author metadata.",
        ],
    }

    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "phase19_attribution_audit.json"
    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    md_lines = [
        "# PHASE19_ATTRIBUTION_AUDIT",
        "",
        f"- generated_at_utc: `{generated_at}`",
        "- method: `git log --follow --pretty=format` per Phase 19 implementation file",
        "- scope: repository commit authorship attribution only",
        "",
        "## Files Scanned",
    ]
    md_lines.extend([f"- `{p}`" for p in PHASE19_FILES])
    md_lines.extend(["", "## Author Touch Summary", ""])
    if authors:
        for a in authors:
            md_lines.append(f"- `{a['author']}`: commit_touches={a['commit_touches']}, files={a['file_count']}")
    else:
        md_lines.append("- none")

    md_lines.extend(["", "## Limits", ""])
    for lim in payload["limits"]:  # type: ignore[index]
        md_lines.append(f"- {lim}")

    md_path = out_dir / "PHASE19_ATTRIBUTION_AUDIT.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    return {
        "json_path": str(json_path.relative_to(repo_root)),
        "md_path": str(md_path.relative_to(repo_root)),
        "author_count": len(authors),
        "scanned_file_count": len(PHASE19_FILES),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build objective Phase 19 attribution audit artifact from git history")
    parser.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    parser.add_argument("--out-dir", default="runs/phase19_state/attribution")
    ns = parser.parse_args()

    repo_root = Path(ns.repo_root).resolve()
    out = run(repo_root, repo_root / ns.out_dir)
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
