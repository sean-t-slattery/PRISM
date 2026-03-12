# PHASE15 Provenance Adjudication

## Canonical evaluation run
- canonical_framework: `src/prism_director/stage15/strict_evaluation.py`
- mode: paper-only
- trust_gate: no downstream rerun is trusted unless balanced + leakage-safe + fallback-free

## Upstream inputs actually used
- candidate_csv: `Remediation/Block C/REMEDIATION_BLOCK_C_CANDIDATE_SET_FOR_RERUN.csv` (`421f1840647a023049bdf9bd4a374b855eea5d4ddbd0f8dbc21bd5166d60c525`)
- market_csv: `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv` (`119580cce74516994b4ca014ea20c02b4be711cf19e1d17f6e0f37c7c9f2a9a7`)
- econ_csv: `Remediation/Block B/REMEDIATION_BLOCK_B_POSITION_SIZING_AND_EXPOSURE.csv` (`4f0bc3087d966ba21ea78a65f59c7068f82ece2ddfa582abc2289b0fdd57e52f`)

## Fallback status
- legacy fallback previously present in Stage10/Stage11 canonical paths: yes
- fallback now hard-disabled in canonical Stage10/Stage11 code paths: yes
- phase15 strict framework uses no source fallback branches: yes

## Output validity
- valid: Phase15 deliverables listed in Governance/PHASE15_GOVERNANCE_SPEC.md
- superseded: legacy fallback-dependent lineage claims and mixed-lineage evaluation outputs

## Input gate issues
- issue: `none`
