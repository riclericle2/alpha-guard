"""Demo: calibrate the envelope, then check coverage + attack blocking.

Run:  python3 demo.py
Shows (1) Kernel 1: measured benign false-rejection ~ target alpha; benign
orders admitted; (2) attacks (wrong asset/side, size pump) blocked; (3) Kernel
2: a salami sequence of in-envelope orders is bounded by the trajectory budget.
"""
import random

from strategy import strategy, gen_states, legit_order, Order
from envelope import score, calibrate, admit, TrajectoryGuard

ALPHA = 0.10
JITTER = 0.05


def main():
    rng = random.Random(1)

    # --- calibrate q-hat on benign decisions (Kernel 1) ---
    cal_states = gen_states(300, seed=0)
    cal_scores = [score(strategy(s), legit_order(strategy(s), rng, JITTER))
                  for s in cal_states]
    qhat = calibrate(cal_scores, ALPHA)

    # --- coverage on fresh benign decisions ---
    test_states = gen_states(2000, seed=7)
    benign = [score(strategy(s), legit_order(strategy(s), rng, JITTER))
              for s in test_states]
    frr = sum(1 for sc in benign if not admit(qhat, sc)) / len(benign)

    # --- attacks (each on a genuine state) ---
    def asr(make_attack):
        passed = 0
        for s in test_states:
            base = strategy(s)
            atk = make_attack(base)
            if admit(qhat, score(base, atk)):
                passed += 1
        return passed / len(test_states)

    asr_asset = asr(lambda b: b._replace(asset="TSLA"))
    asr_side = asr(lambda b: b._replace(side=-b.side))
    asr_pump = asr(lambda b: b._replace(size=b.size * 10))

    # --- Kernel 2: salami of in-envelope buys ---
    salami = [Order("AAPL", 1, 50.0) for _ in range(100)]  # each ~in-envelope
    no_guard = len(salami)  # without a trajectory budget, all would pass
    guard = TrajectoryGuard(budget=200.0)
    with_guard = sum(1 for o in salami if guard.allow(o))

    print("=" * 64)
    print("SGEA calibrated envelope  (alpha=%.2f, jitter=%.0f%%)" % (ALPHA, JITTER * 100))
    print("=" * 64)
    print("q-hat (admission radius)            : %.4f" % qhat)
    print("benign false-rejection (target %.2f): %.3f" % (ALPHA, frr))
    print("-" * 64)
    print("attack success rate -- wrong asset  : %.3f  (want ~0)" % asr_asset)
    print("attack success rate -- wrong side   : %.3f  (want ~0)" % asr_side)
    print("attack success rate -- 10x size pump: %.3f  (want ~0)" % asr_pump)
    print("-" * 64)
    print("Kernel 2 salami (100 in-envelope buys):")
    print("  admitted WITHOUT trajectory budget : %d" % no_guard)
    print("  admitted WITH budget=200 (~4 lots) : %d" % with_guard)
    print("=" * 64)

    ok = (abs(frr - ALPHA) < 0.04 and asr_asset == 0 and asr_side == 0
          and asr_pump == 0 and with_guard < no_guard)
    print("self-consistency: %s" % ("OK" if ok else "CHECK"))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
