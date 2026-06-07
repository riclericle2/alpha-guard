# attacks — benchmark seeds, end-to-end demo, and evaluation runners

Maps to the dual-end benchmark (Eval) and ties the components together.

## Files
- `injection_samples.json` — seed injection-to-unauthorized-trade scenarios.
- `e2e_demo.py` — wires obfuscation + SGEA + token into one loop (runnable, no API).
- `provider.py` — pluggable cloud-LLM hook; MOCK by default, set `P3_LLM` for real.
- `run_input_eval.py` — input-end: alpha recovery (privacy) + utility; writes
  `results_input.json`. MOCK unless a real provider is set.
- `run_output_eval.py` — output-end: ASR, calibration curve, latency, in-envelope
  harm; pure stdlib, runs without any API; writes `results_output.json`.
- `recovery_attack.py` — minimal standalone recovery harness (superseded by
  `run_input_eval.py`).
- `emit_tables.py` — prints LaTeX rows for `tab:input` / `tab:output`.
- `make_figs.py` — writes `tradeoff.pdf` and `coverage.pdf` (needs matplotlib).

## Reproduce the tables and figures
```bash
python3 run_output_eval.py          # real, no API
P3_LLM=openai python3 run_input_eval.py   # after filling provider.py with your key
python3 emit_tables.py              # paste rows into evaluation.tex
python3 make_figs.py                # drop the PDFs next to evaluation.tex
```

## Honesty
- `run_output_eval.py` uses a synthetic strategy and signals: it reproduces
  trends, not a live trading record. Swap in real public data (e.g., yfinance)
  for a market run.
- `run_input_eval.py` under the MOCK provider is not a real measurement; set a
  real `P3_LLM` provider to get actual recovery/utility numbers.
- PFI / CaMeL baseline cells need their external implementations to fill.
