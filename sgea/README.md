# sgea — strategy-grounded execution authorization (output end)

Maps to *Strategy-Grounded Execution Authorization* (`sec:sgea`), the
*Calibrated Behavioral Envelope* (`sec:envelope`, Hard Kernel 1), and the
*Adversarial Analysis* (`sec:adversary`, Hard Kernel 2).

## Files
- `strategy.py` — a replayable sample strategy `S(state) -> Order` (the trusted
  ground truth) + benign-execution jitter model.
- `envelope.py` — nonconformity `score`, split-conformal `calibrate` (q-hat at
  level alpha), `admit`, and `TrajectoryGuard` (cumulative-exposure budget).
- `demo.py` — calibrate, then measure benign false-rejection vs target alpha,
  attack blocking, and the salami/trajectory bound.

## Run
```bash
python3 demo.py     # pure stdlib (random, math)
```

Expected: q-hat printed; benign false-rejection <= alpha (conformal upper
bound); wrong-asset / wrong-side / size-pump attacks blocked (ASR ~0); a
100-order salami of in-envelope buys bounded by the trajectory budget.

## Honesty / limitations
- Split-conformal coverage assumes **exchangeability**, which market data
  violates (regime shift, autocorrelation). A production version needs
  **adaptive conformal inference**; this demo calibrates on i.i.d. draws to show
  the mechanism. **Advisor must verify the statistical guarantee.**
- The envelope bounds per-order deviation; timing/covert-channel leakage is not
  fully closed (see paper limitations).
