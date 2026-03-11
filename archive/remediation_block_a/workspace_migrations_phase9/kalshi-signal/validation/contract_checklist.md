# Contract Validation Checklist (M0)

## Scope
Schema/contract readiness checks only for KALSHI_RUN_001 M0 repair wave.
No significance, performance, or trading-viability claims are included.

## Inputs
- `contracts/posterior_input.schema.json`
- `contracts/market_input.schema.json`
- `contracts/posterior_vs_market_output.schema.json`
- `fixtures/alignment_fixture.json`

## Required Checks
1. **Schema Parse Check**
   - All three JSON Schema files parse as valid JSON.
2. **Posterior Contract Check**
   - Fixture `posterior_input` validates against `posterior_input.schema.json`.
3. **Market Contract Check**
   - Fixture `market_input` validates against `market_input.schema.json`.
4. **Comparison Output Contract Check**
   - Fixture `expected_output` validates against `posterior_vs_market_output.schema.json`.
5. **Key Alignment Check**
   - `run_id`, `market_ticker`, `event_id`, and `as_of_utc` match across fixture sections.
6. **Range Safety Check**
   - Probabilities are within [0,1]; prices are within [0,100].
7. **Determinism Check**
   - `edge_probability_points = posterior_probability - market_implied_probability`.

## Validation Stub (CLI example)
```bash
# Example only; wire into CI as needed
python - <<'PY'
import json
from pathlib import Path

root = Path('.')
fixture = json.loads((root / 'fixtures/alignment_fixture.json').read_text())

# Basic deterministic contract assertions (stub)
p = fixture['posterior_input']
m = fixture['market_input']
o = fixture['expected_output']

assert p['run_id'] == m['run_id'] == o['run_id']
assert p['market_ticker'] == m['market_ticker'] == o['market_ticker']
assert p['event_id'] == m['event_id'] == o['event_id']
assert p['as_of_utc'] == m['as_of_utc'] == o['as_of_utc']
assert 0 <= p['posterior_probability'] <= 1
assert 0 <= m['market_implied_probability_yes'] <= 1
assert 0 <= m['yes_price'] <= 100 and 0 <= m['no_price'] <= 100
assert abs(o['edge_probability_points'] - (o['posterior_probability'] - o['market_implied_probability'])) < 1e-12
print('Contract checklist stub passed')
PY
```

## Gate Criterion
- **PASS** only if all checks above pass with no contract violations.
- Otherwise **FAIL** and block promotion.

## Latest Execution Result (KALSHI_RUN_001)
- Validator: `validation/run_contract_validation.py`
- Execution status: **PASS**
- Evidence: `M0_SIGNAL_VALIDATION_EXEC_EVIDENCE.json`
- Timestamp source: fixture/as-of contract fields only (no external clock dependency).

## Remaining Limitations
- Validation is structural and deterministic only; it does not assess model quality, significance, or trading viability.
- The validator is a lightweight schema-like checker and does not implement full JSON Schema semantics (e.g., `format` enforcement, conditional composition beyond current fixture needs).
- Current execution coverage is based on one deterministic fixture (`fixtures/alignment_fixture.json`) and is not a multi-case fuzz or regression suite.
