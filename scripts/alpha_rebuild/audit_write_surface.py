#!/usr/bin/env python3
"""Static write-surface and relay audit for the alpha-rebuild boundary.

This deliberately does more than search for ``create_order(``: it parses Python
ASTs, detects known HTTP mutation constructs, follows literal subprocess Python
launches, checks that retired launchers have an unconditional main-entry guard,
and checks that the connector's retained mutation names fail closed.

It is a containment audit, not a claim that a venue API is compatible or that a
strategy has alpha.  It never imports application modules and never opens a
network connection.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping, Optional


REPO_ROOT = Path(__file__).resolve().parents[2]
POLICY_PATH = REPO_ROOT / "docs" / "project-plan" / "alpha-rebuild" / "A0_WRITE_SURFACE_POLICY.json"
MUTATION_METHOD_NAMES = frozenset({"create_order", "cancel_order", "decrease_order"})
HTTP_MUTATION_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})


@dataclass(frozen=True)
class Finding:
    severity: str
    category: str
    path: str
    line: int
    detail: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "severity": self.severity,
            "category": self.category,
            "path": self.path,
            "line": self.line,
            "detail": self.detail,
        }


@dataclass
class ScanResult:
    findings: list[Finding] = field(default_factory=list)
    relay_edges: list[dict[str, Any]] = field(default_factory=list)
    mutation_definitions: list[dict[str, Any]] = field(default_factory=list)
    scanned_files: int = 0


def _load_policy(path: Path = POLICY_PATH) -> Mapping[str, Any]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"policy must be a JSON object: {path}")
    return raw


def _repo_revision(root: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True, stderr=subprocess.DEVNULL
        ).strip()
    except Exception:
        return "UNKNOWN"


def _rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix()


def _call_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _call_name(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return ""


def _literal_str(node: ast.AST) -> Optional[str]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _keyword_string(call: ast.Call, key: str) -> Optional[str]:
    for keyword in call.keywords:
        if keyword.arg == key:
            return _literal_str(keyword.value)
    return None


def _literal_strings(node: ast.AST) -> Iterable[str]:
    """Return literal strings nested in a command/list expression."""

    value = _literal_str(node)
    if value is not None:
        yield value
    elif isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        for element in node.elts:
            yield from _literal_strings(element)


def _main_has_retirement_guard(tree: ast.Module) -> bool:
    for node in tree.body:
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.name != "main":
            continue
        for statement in node.body[:4]:
            for call in ast.walk(statement):
                if isinstance(call, ast.Call) and _call_name(call.func).endswith("assert_legacy_write_entrypoint_retired"):
                    return True
        return False
    return False


def _is_test_only(rel_path: str, policy: Mapping[str, Any]) -> bool:
    return rel_path in set(policy.get("test_only_paths", [])) or rel_path.startswith("tests/")


def _is_retired_entrypoint(rel_path: str, policy: Mapping[str, Any]) -> bool:
    return rel_path in set(policy.get("retired_entrypoints", []))


def _is_connector_mutation_stub(rel_path: str, policy: Mapping[str, Any]) -> bool:
    return rel_path == str(policy.get("connector_mutation_stub", ""))


def _is_non_venue_http_mutation(rel_path: str, policy: Mapping[str, Any]) -> bool:
    return rel_path in set(policy.get("non_venue_http_mutation_allowlist", []))


def _is_ignored(rel_path: str, policy: Mapping[str, Any]) -> bool:
    ignored_dirs = set(policy.get("ignored_directories", []))
    return any(part in ignored_dirs for part in Path(rel_path).parts)


def _add(result: ScanResult, severity: str, category: str, rel_path: str, node: ast.AST, detail: str) -> None:
    result.findings.append(
        Finding(severity=severity, category=category, path=rel_path, line=int(getattr(node, "lineno", 0)), detail=detail)
    )


class _Visitor(ast.NodeVisitor):
    def __init__(self, *, root: Path, path: Path, policy: Mapping[str, Any], result: ScanResult) -> None:
        self.root = root
        self.path = path
        self.rel_path = _rel(root, path)
        self.policy = policy
        self.result = result

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        if node.name in MUTATION_METHOD_NAMES:
            has_retirement_raise = any(
                isinstance(child, ast.Call) and _call_name(child.func).endswith("raise_write_surface_retired")
                for child in ast.walk(node)
            )
            has_http_call = any(
                isinstance(child, ast.Call)
                and isinstance(child.func, ast.Attribute)
                and child.func.attr == "_request_json"
                for child in ast.walk(node)
            )
            self.result.mutation_definitions.append(
                {
                    "path": self.rel_path,
                    "line": node.lineno,
                    "name": node.name,
                    "retired_stub": has_retirement_raise and not has_http_call,
                }
            )
            if not _is_connector_mutation_stub(self.rel_path, self.policy):
                _add(
                    self.result,
                    "FAIL",
                    "UNEXPECTED_MUTATION_DEFINITION",
                    self.rel_path,
                    node,
                    f"{node.name} may define a mutation surface outside the designated connector stub",
                )
            elif not (has_retirement_raise and not has_http_call):
                _add(
                    self.result,
                    "FAIL",
                    "MUTATION_STUB_NOT_FAIL_CLOSED",
                    self.rel_path,
                    node,
                    f"{node.name} must call raise_write_surface_retired and must not call _request_json",
                )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        name = _call_name(node.func)
        attr = node.func.attr if isinstance(node.func, ast.Attribute) else ""

        if attr in MUTATION_METHOD_NAMES:
            if not _is_test_only(self.rel_path, self.policy):
                _add(
                    self.result,
                    "FAIL",
                    "MUTATION_CALLSITE",
                    self.rel_path,
                    node,
                    f"direct call to {attr}; only test-only paths may invoke retired connector methods",
                )

        if name.endswith("getattr"):
            for value in _literal_strings(node):
                if value in MUTATION_METHOD_NAMES:
                    _add(
                        self.result,
                        "FAIL",
                        "DYNAMIC_MUTATION_LOOKUP",
                        self.rel_path,
                        node,
                        f"dynamic lookup of retired mutation method {value}",
                    )

        if attr == "_request_json":
            method = _keyword_string(node, "method")
            if method and method.upper() in HTTP_MUTATION_VERBS:
                _add(
                    self.result,
                    "FAIL",
                    "RAW_HTTP_MUTATION",
                    self.rel_path,
                    node,
                    f"_request_json uses mutation verb {method.upper()}",
                )

        if name in {"urllib.request.Request", "requests.request"} and not _is_non_venue_http_mutation(self.rel_path, self.policy):
            method = _keyword_string(node, "method")
            if method and method.upper() in HTTP_MUTATION_VERBS:
                _add(
                    self.result,
                    "FAIL",
                    "RAW_HTTP_MUTATION",
                    self.rel_path,
                    node,
                    f"{name} uses mutation verb {method.upper()}",
                )
        if name in {"requests.post", "requests.put", "requests.patch", "requests.delete"} and not _is_non_venue_http_mutation(self.rel_path, self.policy):
            _add(self.result, "FAIL", "RAW_HTTP_MUTATION", self.rel_path, node, f"{name} is a mutation call")

        if name.endswith("subprocess.run") or name.endswith("subprocess.call") or name.endswith("subprocess.check_call"):
            if node.args:
                for value in _literal_strings(node.args[0]):
                    normalized = value.replace("\\", "/")
                    marker = "scripts/"
                    if marker in normalized and normalized.endswith(".py"):
                        target = normalized[normalized.index(marker) :]
                        self.result.relay_edges.append(
                            {
                                "from": self.rel_path,
                                "line": node.lineno,
                                "to": target,
                                "kind": "subprocess_python_literal",
                            }
                        )

        self.generic_visit(node)


def audit_repo(root: Path = REPO_ROOT, policy_path: Path = POLICY_PATH) -> dict[str, Any]:
    """Return a deterministic, JSON-serializable audit report."""

    policy = _load_policy(policy_path)
    result = ScanResult()
    source_roots = [root / part for part in policy.get("source_roots", ["src", "scripts", "tests"])]

    for source_root in source_roots:
        if not source_root.exists():
            continue
        for path in sorted(source_root.rglob("*.py")):
            rel_path = _rel(root, path)
            if _is_ignored(rel_path, policy):
                continue
            result.scanned_files += 1
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            except SyntaxError as exc:
                _add(result, "FAIL", "PARSE_ERROR", rel_path, exc, str(exc))
                continue
            if _is_retired_entrypoint(rel_path, policy) and not _main_has_retirement_guard(tree):
                _add(
                    result,
                    "FAIL",
                    "RETIRED_ENTRYPOINT_NOT_GUARDED",
                    rel_path,
                    tree,
                    "retired launcher must call assert_legacy_write_entrypoint_retired at the start of main",
                )
            _Visitor(root=root, path=path, policy=policy, result=result).visit(tree)

    findings = sorted((item.as_dict() for item in result.findings), key=lambda item: (item["severity"], item["path"], item["line"], item["category"]))
    relay_edges = sorted(result.relay_edges, key=lambda item: (item["from"], item["line"], item["to"]))
    mutation_definitions = sorted(result.mutation_definitions, key=lambda item: (item["path"], item["line"], item["name"]))
    failures = [item for item in findings if item["severity"] == "FAIL"]
    policy_bytes = policy_path.read_bytes()
    return {
        "audit_id": "A0_WRITE_SURFACE_STATIC_CALL_GRAPH",
        "audit_version": str(policy.get("version", "UNKNOWN")),
        "repo_revision": _repo_revision(root),
        "policy_path": _rel(root, policy_path),
        "policy_sha256": hashlib.sha256(policy_bytes).hexdigest(),
        "scope": list(policy.get("source_roots", [])),
        "scanned_files": result.scanned_files,
        "summary": {
            "status": "PASS" if not failures else "FAIL",
            "failure_count": len(failures),
            "finding_count": len(findings),
            "relay_edge_count": len(relay_edges),
            "mutation_definition_count": len(mutation_definitions),
        },
        "retired_entrypoints": list(policy.get("retired_entrypoints", [])),
        "findings": findings,
        "relay_edges": relay_edges,
        "mutation_definitions": mutation_definitions,
        "limitations": [
            "Static analysis cannot prove behavior reached through native extensions, dynamically generated code, or external shells not represented as literal Python calls.",
            "A PASS proves only the configured repository scope and policy; it does not authorize any order, validate venue compatibility, or establish alpha.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit PRISM's retired order-mutation surface without network access.")
    parser.add_argument("--out", type=Path, help="Write the JSON report to this path.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero unless the audit passes.")
    args = parser.parse_args()

    report = audit_repo()
    report["generated_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    encoded = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    if args.check and report["summary"]["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
