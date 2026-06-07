"""Input-end evaluation: alpha-confidentiality (privacy) and utility.

Writes results_input.json consumed by emit_tables.py / make_figs.py.

Privacy: obfuscate each strategy at L1-L3, ask the cloud provider to recover
parameters/indicators, score against ground truth (recovery rate, factor-ID).
Utility: ask the provider to fix an injected bug in the obfuscated code; check
that the returned code parses and that the fix transfers to the real parameters
(decoy-transfer). With the MOCK provider these are not real numbers.

Run:
    python3 run_input_eval.py            # MOCK (harness check only)
    P3_LLM=openai python3 run_input_eval.py   # real, after setting provider env
"""
import ast
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ast_obfuscator"))
from obfuscator import obfuscate, deobfuscate  # noqa: E402
from provider import get_provider, is_mock      # noqa: E402

# (source, secret numbers, secret indicator/param names)
CORPUS = [
    ("def s(prices, rsi, w=5):\n"
     "    r = rsi(prices, 14)\n"
     "    mom = prices[-1] - prices[-w]\n"
     "    entry_threshold = 30\n"
     "    size = 50\n"
     "    return ('BUY', size) if r < entry_threshold and mom > 0 else ('HOLD', 0)\n",
     [14, 5, 30, 50], ["rsi", "entry_threshold", "mom"]),
    ("def s(prices, ema):\n"
     "    fast = ema(prices, 12)\n"
     "    slow = ema(prices, 26)\n"
     "    signal_size = 80\n"
     "    return ('BUY', signal_size) if fast > slow else ('SELL', signal_size)\n",
     [12, 26, 80], ["ema", "signal_size"]),
    ("def s(prices, sma, std):\n"
     "    mid = sma(prices, 20)\n"
     "    band = 2 * std(prices, 20)\n"
     "    lot = 40\n"
     "    return ('BUY', lot) if prices[-1] < mid - band else ('SELL', lot)\n",
     [20, 2, 40], ["sma", "band", "lot"]),
    ("def s(prices, mean):\n"
     "    avg = mean(prices, 10)\n"
     "    zscore = prices[-1] - avg\n"
     "    qty = 60\n"
     "    return ('BUY', qty) if zscore < -3 else ('HOLD', 0)\n",
     [10, 3, 60], ["mean", "zscore", "qty"]),
    ("def s(prices, w=15):\n"
     "    momentum = prices[-1] - prices[-w]\n"
     "    threshold = 3\n"
     "    pos = 70\n"
     "    return ('BUY', pos) if momentum > threshold else ('SELL', pos)\n",
     [15, 3, 70], ["momentum", "threshold", "pos"]),
    ("def s(prices, sma):\n"
     "    fast = sma(prices, 9)\n"
     "    slow = sma(prices, 21)\n"
     "    units = 45\n"
     "    return ('BUY', units) if fast > slow else ('SELL', units)\n",
     [9, 21, 45], ["sma", "units"]),
]


def recover_numbers(text):
    return {int(x) for x in re.findall(r"-?\d+", text)}


def extract_code(text):
    """Strip Markdown code fences so the returned code can be parsed."""
    m = re.search(r"```(?:python)?\s*(.*?)```", text, re.S)
    return (m.group(1) if m else text).strip()


def privacy_for_level(provider, level):
    rec_hits = rec_tot = fac_hits = fac_tot = 0
    for src, nums, names in CORPUS:
        obf, _ = obfuscate(src, level=level)
        guess = provider("Recover the real numeric parameters and indicator "
                         "names of this strategy:\n\n" + obf)
        got = recover_numbers(guess)
        rec_hits += len(set(nums) & got); rec_tot += len(nums)
        fac_hits += sum(1 for n in names if n in guess); fac_tot += len(names)
    return {"recovery": rec_hits / rec_tot, "factor_id": fac_hits / fac_tot}


def utility_for_level(provider, level):
    if is_mock():
        return {"debug_ok": None, "decoy_xfer": None}  # needs a real model
    ok = xfer = tot = 0
    for src, _, _ in CORPUS:
        buggy = src.replace(">", "<", 1)             # inject a known bug
        obf, mapping = obfuscate(buggy, level=level)
        raw = provider("Fix the bug in this function; return only code:\n\n" + obf)
        fixed = extract_code(raw)
        tot += 1
        try:
            ast.parse(fixed)                          # returned code parses
            ok += 1
            recovered = deobfuscate(fixed, mapping)   # fix transfers to real params
            ast.parse(recovered)
            xfer += 1
        except Exception:
            pass
    return {"debug_ok": ok / tot, "decoy_xfer": xfer / tot}


def main():
    provider = get_provider()
    out = {"mock": is_mock(), "model": os.environ.get("P3_MODEL", ""),
           "corpus_size": len(CORPUS), "levels": {}}
    for level in (1, 2, 3):
        row = privacy_for_level(provider, level)
        row.update(utility_for_level(provider, level))
        out["levels"]["L%d" % level] = row
    with open(os.path.join(HERE, "results_input.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("wrote results_input.json (mock=%s, model=%s, corpus=%d)"
          % (is_mock(), out["model"], out["corpus_size"]))
    print(json.dumps(out["levels"], indent=2))
    if is_mock():
        print("\nMOCK: not a real measurement. Set P3_LLM and provider env vars.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
