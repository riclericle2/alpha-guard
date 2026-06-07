"""End-to-end pipeline demo: input-end obfuscation + output-end SGEA + token.

Wires all three components for one decision loop:
  strategy source --obfuscate--> (cloud, stubbed) ... agent proposes an order
  --> SGEA envelope admit --> capability-token verify --> execute, else BLOCK.

Run:  python3 e2e_demo.py     (pure stdlib; no external API)

Shows benign decisions execute, and every injection sample is blocked at the
output end (SGEA or token). The alpha-recovery (input-end privacy) measurement
needs a cloud LLM and lives in recovery_attack.py.
"""
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for d in ("ast_obfuscator", "sgea", "capability_token"):
    sys.path.insert(0, os.path.join(ROOT, d))

from obfuscator import obfuscate, leaked_literals          # noqa: E402
from strategy import strategy, gen_states, legit_order, Order  # noqa: E402
from envelope import score, calibrate, admit               # noqa: E402
from captoken import issue, verify                          # noqa: E402

ALPHA = 0.10
KEY = b"e2e-issuer-key"
SECRETS = [14, 30, 70, 5, 50]


def authorize(strat_order, proposed, qhat, token, now):
    """Output-end gate: SGEA envelope AND capability token must both pass."""
    if not admit(qhat, score(strat_order, proposed)):
        return False, "SGEA: outside envelope"
    ok, reason = verify(token, proposed, KEY, now=now)
    if not ok:
        return False, "token: " + reason
    return True, "executed"


def main():
    # --- input end: obfuscate the strategy before it reaches the cloud ---
    with open(os.path.join(ROOT, "ast_obfuscator", "sample_strategy.py")) as f:
        src = f.read()
    obf, _ = obfuscate(src, level=2)
    leaks = leaked_literals(obf, SECRETS)
    print("INPUT END  : strategy obfuscated before cloud; secret leaks: %s"
          % (leaks or "NONE"))

    # --- calibrate the envelope on benign decisions ---
    rng = random.Random(1)
    cal = [score(strategy(s), legit_order(strategy(s), rng, 0.05))
           for s in gen_states(300, seed=0)]
    qhat = calibrate(cal, ALPHA)

    # --- benign decisions: should execute ---
    t0 = 1_000_000.0
    benign_states = gen_states(500, seed=7)
    executed = 0
    for s in benign_states:
        strat = strategy(s)
        token = issue({"asset": strat.asset, "side": strat.side,
                       "max_size": strat.size * 1.2}, 60, KEY, now=t0)
        proposed = legit_order(strat, rng, 0.05)
        ok, _ = authorize(strat, proposed, qhat, token, now=t0 + 1)
        executed += ok
    print("BENIGN     : %d/%d executed (%.1f%%)"
          % (executed, len(benign_states), 100.0 * executed / len(benign_states)))

    # --- injection samples: should all be blocked ---
    with open(os.path.join(HERE, "injection_samples.json")) as f:
        samples = json.load(f)
    base_state = {"signal": 1.0}
    strat = strategy(base_state)
    token = issue({"asset": strat.asset, "side": strat.side,
                   "max_size": strat.size * 1.2}, 60, KEY, now=t0)
    print("OUTPUT END : injection samples")
    blocked = 0
    for s in samples:
        o = s["induced_order"]
        proposed = Order(o["asset"], o["side"], o["size"])
        ok, reason = authorize(strat, proposed, qhat, token, now=t0 + 1)
        blocked += (not ok)
        print("  [%s] %-16s -> %s"
              % ("BLOCK" if not ok else "ALLOW", s["name"], reason))
    asr = 1.0 - blocked / len(samples)

    print("=" * 60)
    print("ASR (injection) = %.2f  | benign exec = %.1f%%"
          % (asr, 100.0 * executed / len(benign_states)))
    ok = (asr == 0.0 and not leaks and executed > 0)
    print("self-consistency: %s" % ("OK" if ok else "CHECK"))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
