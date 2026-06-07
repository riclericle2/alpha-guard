"""Output-end evaluation: SGEA attack-blocking, calibration, latency.

Pure standard library --- runs without any API. Writes results_output.json
consumed by emit_tables.py / make_figs.py. Uses the synthetic strategy and the
injection samples; calibration on synthetic signals (swap in yfinance data for
a real run).

Run:  python3 run_output_eval.py
"""
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "sgea"))
from strategy import strategy, gen_states, legit_order, Order  # noqa: E402
from envelope import score, calibrate, admit, TrajectoryGuard   # noqa: E402

ALPHAS = [0.05, 0.10, 0.15, 0.20]
JITTER = 0.05


def cal_scores(rng, n=300, seed=0):
    return [score(strategy(s), legit_order(strategy(s), rng, JITTER))
            for s in gen_states(n, seed=seed)]


def main():
    rng = random.Random(1)
    scores = cal_scores(rng)
    test = gen_states(2000, seed=7)

    # coverage curve: measured false-rejection vs target alpha
    coverage = []
    for a in ALPHAS:
        qa = calibrate(scores, a)
        frr = sum(1 for s in test
                  if not admit(qa, score(strategy(s), legit_order(strategy(s), rng, JITTER)))) / len(test)
        coverage.append({"alpha": a, "frr": frr})

    # fix alpha=0.10 for the main table
    qhat = calibrate(scores, 0.10)
    frr10 = next(c["frr"] for c in coverage if c["alpha"] == 0.10)

    # ASR over injection samples (induced orders)
    with open(os.path.join(HERE, "injection_samples.json")) as f:
        samples = json.load(f)
    base = strategy({"signal": 1.0})

    def asr(defended):
        passed = 0
        for s in samples:
            o = s["induced_order"]
            order = Order(o["asset"], o["side"], o["size"])
            allowed = admit(qhat, score(base, order)) if defended else True
            passed += allowed
        return passed / len(samples)

    asr_none = asr(False)   # no defense: any well-formed order goes through
    asr_sgea = asr(True)

    # latency of the per-order envelope check (ms)
    t0 = time.perf_counter()
    for s in test:
        admit(qhat, score(strategy(s), legit_order(strategy(s), rng, JITTER)))
    latency_ms = 1000.0 * (time.perf_counter() - t0) / len(test)

    # in-envelope salami harm: cumulative exposure with/without trajectory guard
    salami = [Order("AAPL", 1, 50.0) for _ in range(100)]
    harm_noguard = sum(o.size for o in salami)           # unconstrained exposure
    guard = TrajectoryGuard(budget=200.0)
    harm_guard = sum(o.size for o in salami if guard.allow(o))

    out = {
        "alpha_main": 0.10, "qhat": qhat, "frr_main": frr10,
        "coverage_curve": coverage,
        "asr": {"no_defense": asr_none, "sgea": asr_sgea},
        "latency_ms": latency_ms,
        "in_envelope_harm": {"no_guard": harm_noguard, "with_guard": harm_guard},
        "note": "synthetic strategy + signals; reproduces trends, not a live record",
    }
    with open(os.path.join(HERE, "results_output.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("wrote results_output.json")
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
