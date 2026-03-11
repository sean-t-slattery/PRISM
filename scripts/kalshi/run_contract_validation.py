#!/usr/bin/env python3
"""Lightweight local structural validator for M0 contract fixtures.

This script performs deterministic, local-only checks:
- JSON parse checks for schemas and fixture
- Structural checks of fixture sections against schema contracts
  (required keys, additionalProperties=false, primitive/object/array types,
   enum membership, numeric minimum/maximum)
- Cross-section key alignment checks
- Range safety checks
- Determinism check for edge_probability_points

Outputs JSON evidence to M0_SIGNAL_VALIDATION_EXEC_EVIDENCE.json and exits 0 on pass,
1 on failure.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_PATH = ROOT / "M0_SIGNAL_VALIDATION_EXEC_EVIDENCE.json"

SCHEMA_PATHS = {
    "posterior_input": ROOT / "contracts/posterior_input.schema.json",
    "market_input": ROOT / "contracts/market_input.schema.json",
    "expected_output": ROOT / "contracts/posterior_vs_market_output.schema.json",
}
FIXTURE_PATH = ROOT / "fixtures/alignment_fixture.json"


def is_type(value: Any, schema_type: str) -> bool:
    if schema_type == "object":
        return isinstance(value, dict)
    if schema_type == "array":
        return isinstance(value, list)
    if schema_type == "string":
        return isinstance(value, str)
    if schema_type == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if schema_type == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if schema_type == "boolean":
        return isinstance(value, bool)
    if schema_type == "null":
        return value is None
    return False


def check_schema_like(value: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    schema_type = schema.get("type")
    if schema_type:
        allowed_types = schema_type if isinstance(schema_type, list) else [schema_type]
        if not any(is_type(value, t) for t in allowed_types):
            errors.append(f"{path}: expected type {allowed_types}, got {type(value).__name__}")
            return

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value {value!r} not in enum {schema['enum']}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        minimum = schema.get("minimum")
        maximum = schema.get("maximum")
        if minimum is not None and value < minimum:
            errors.append(f"{path}: value {value} < minimum {minimum}")
        if maximum is not None and value > maximum:
            errors.append(f"{path}: value {value} > maximum {maximum}")

    if isinstance(value, str):
        min_length = schema.get("minLength")
        if min_length is not None and len(value) < min_length:
            errors.append(f"{path}: length {len(value)} < minLength {min_length}")

    if isinstance(value, dict):
        props = schema.get("properties", {})
        required = schema.get("required", [])
        for req in required:
            if req not in value:
                errors.append(f"{path}: missing required property {req!r}")

        if schema.get("additionalProperties") is False:
            for key in value.keys():
                if key not in props:
                    errors.append(f"{path}: additional property not allowed: {key!r}")

        for key, prop_schema in props.items():
            if key in value:
                check_schema_like(value[key], prop_schema, f"{path}.{key}", errors)

    if isinstance(value, list) and "items" in schema:
        item_schema = schema["items"]
        for idx, item in enumerate(value):
            check_schema_like(item, item_schema, f"{path}[{idx}]", errors)


def main() -> int:
    errors: list[str] = []
    checks: list[dict[str, Any]] = []

    schemas: dict[str, dict[str, Any]] = {}
    # 1) Parse checks
    for name, path in SCHEMA_PATHS.items():
        try:
            schemas[name] = json.loads(path.read_text())
            checks.append({"check": f"schema_parse:{name}", "status": "PASS"})
        except Exception as exc:  # noqa: BLE001
            msg = f"schema_parse:{name} failed: {exc}"
            errors.append(msg)
            checks.append({"check": f"schema_parse:{name}", "status": "FAIL", "error": str(exc)})

    try:
        fixture = json.loads(FIXTURE_PATH.read_text())
        checks.append({"check": "fixture_parse", "status": "PASS"})
    except Exception as exc:  # noqa: BLE001
        errors.append(f"fixture_parse failed: {exc}")
        checks.append({"check": "fixture_parse", "status": "FAIL", "error": str(exc)})
        fixture = {}

    # 2-4) Structural contract checks
    for section_name, schema_name in [
        ("posterior_input", "posterior_input"),
        ("market_input", "market_input"),
        ("expected_output", "expected_output"),
    ]:
        section_errors_before = len(errors)
        section_value = fixture.get(section_name)
        if section_value is None:
            errors.append(f"{section_name}: missing section in fixture")
        elif schema_name in schemas:
            check_schema_like(section_value, schemas[schema_name], section_name, errors)

        if len(errors) == section_errors_before:
            checks.append({"check": f"contract:{section_name}", "status": "PASS"})
        else:
            checks.append({"check": f"contract:{section_name}", "status": "FAIL"})

    p = fixture.get("posterior_input", {})
    m = fixture.get("market_input", {})
    o = fixture.get("expected_output", {})

    # 5) Key alignment check
    aligned_fields = ["run_id", "market_ticker", "event_id", "as_of_utc"]
    key_align_ok = True
    for field in aligned_fields:
        vals = [p.get(field), m.get(field), o.get(field)]
        if not (vals[0] == vals[1] == vals[2]):
            key_align_ok = False
            errors.append(f"key_alignment:{field} mismatch values={vals}")
    checks.append({"check": "key_alignment", "status": "PASS" if key_align_ok else "FAIL"})

    # 6) Range safety
    range_ok = True
    def in_range(x: Any, lo: float, hi: float) -> bool:
        return isinstance(x, (int, float)) and not isinstance(x, bool) and lo <= float(x) <= hi

    if not in_range(p.get("posterior_probability"), 0, 1):
        range_ok = False
        errors.append("range: posterior_input.posterior_probability not in [0,1]")
    if not in_range(m.get("market_implied_probability_yes"), 0, 1):
        range_ok = False
        errors.append("range: market_input.market_implied_probability_yes not in [0,1]")
    if not in_range(o.get("posterior_probability"), 0, 1):
        range_ok = False
        errors.append("range: expected_output.posterior_probability not in [0,1]")
    if not in_range(o.get("market_implied_probability"), 0, 1):
        range_ok = False
        errors.append("range: expected_output.market_implied_probability not in [0,1]")
    if not in_range(m.get("yes_price"), 0, 100):
        range_ok = False
        errors.append("range: market_input.yes_price not in [0,100]")
    if not in_range(m.get("no_price"), 0, 100):
        range_ok = False
        errors.append("range: market_input.no_price not in [0,100]")

    checks.append({"check": "range_safety", "status": "PASS" if range_ok else "FAIL"})

    # 7) Determinism check
    deterministic_ok = True
    lhs = o.get("edge_probability_points")
    rhs_a = o.get("posterior_probability")
    rhs_b = o.get("market_implied_probability")
    if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in [lhs, rhs_a, rhs_b]):
        deterministic_ok = False
        errors.append("determinism: edge/posterior/market_implied must be numeric")
    else:
        expected = float(rhs_a) - float(rhs_b)
        if not math.isclose(float(lhs), expected, rel_tol=0.0, abs_tol=1e-12):
            deterministic_ok = False
            errors.append(
                f"determinism: edge_probability_points={lhs} != posterior_probability-market_implied_probability={expected}"
            )
    checks.append({"check": "determinism", "status": "PASS" if deterministic_ok else "FAIL"})

    overall = "PASS" if not errors else "FAIL"
    evidence = {
        "run_id": p.get("run_id", "UNKNOWN"),
        "validator": {
            "name": "run_contract_validation.py",
            "mode": "lightweight_structural",
        },
        "inputs": {
            "fixture": str(FIXTURE_PATH.relative_to(ROOT)),
            "schemas": {k: str(v.relative_to(ROOT)) for k, v in SCHEMA_PATHS.items()},
        },
        "checks": checks,
        "overall_status": overall,
        "errors": errors,
    }

    EVIDENCE_PATH.write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"overall_status={overall}")
    print(f"evidence_path={EVIDENCE_PATH}")
    if errors:
        for err in errors:
            print(f"ERROR: {err}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
