# Properties and limitations (Stage 7)

## Desirable properties

- Strategy is monotone in posterior mean (higher mean => more likely YES action).
- Risk is bounded per contract by construction (payout in [0,1]).

## Limitations

- Entry prices are assumed from model outputs, not real quotes.
- No slippage/spread/latency modeling yet (requires additional microstructure artifacts).
- Uses final posterior only; a real strategy would use time-indexed signals.
