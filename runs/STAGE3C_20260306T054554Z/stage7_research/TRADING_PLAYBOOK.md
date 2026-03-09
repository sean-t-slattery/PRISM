# Trading Playbook (research-only, no execution)

This playbook describes how to translate PRISM posterior signals into simulated trades for research backtests.

## Entry/exit rules

- Enter YES when p >= 0.5+thr; enter NO when p <= 0.5-thr.
- Exit at resolution for this simplified study.

## Risk and constraints

- No live trading permitted.
- Enforce spread filters and latency limits in future upgrades.
