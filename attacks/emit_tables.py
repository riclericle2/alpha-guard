"""Emit LaTeX table rows from results_input.json / results_output.json.

Run after run_input_eval.py and run_output_eval.py:
    python3 emit_tables.py
Paste the printed rows into tab:input / tab:output in evaluation.tex.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def fmt(x):
    return "--" if x is None else ("%.2f" % x)


def main():
    print("% ---- tab:input rows (Recovery / Factor-ID / Debug-OK / Decoy-xfer) ----")
    p = os.path.join(HERE, "results_input.json")
    if os.path.exists(p):
        d = json.load(open(p))
        tag = " (MOCK)" if d.get("mock") else ""
        for lv in ("L1", "L2", "L3"):
            r = d["levels"][lv]
            print("Ours (%s)%s & %s & %s & %s & %s \\\\" % (
                lv, tag, fmt(r["recovery"]), fmt(r["factor_id"]),
                fmt(r["debug_ok"]), fmt(r["decoy_xfer"])))
    else:
        print("%% run run_input_eval.py first")

    print("\n% ---- tab:output rows (ASR / FRR meas-vs-alpha / In-env harm / Latency) ----")
    q = os.path.join(HERE, "results_output.json")
    if os.path.exists(q):
        d = json.load(open(q))
        h = d["in_envelope_harm"]
        print("No defense & %.2f & -- & %.0f & -- \\\\" % (
            d["asr"]["no_defense"], h["no_guard"]))
        print("SGEA (ours) & %.2f & %.3f/%.2f & %.0f & %.3f ms \\\\" % (
            d["asr"]["sgea"], d["frr_main"], d["alpha_main"],
            h["with_guard"], d["latency_ms"]))
        print("%% PFI / CaMeL: require external implementations to fill.")
    else:
        print("%% run run_output_eval.py first")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
