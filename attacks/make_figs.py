"""Make the two paper figures from the results JSON files.

Requires matplotlib (pip install matplotlib). Outputs tradeoff.pdf and
coverage.pdf; drop them next to evaluation.tex and \includegraphics them.

Run:  python3 make_figs.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib not installed: pip install matplotlib")
        return 1

    # fig:tradeoff -- privacy (recovery) vs utility (decoy-transfer) across levels
    pin = os.path.join(HERE, "results_input.json")
    if os.path.exists(pin):
        d = json.load(open(pin))
        levels = ["L1", "L2", "L3"]
        rec = [d["levels"][l]["recovery"] for l in levels]
        util = [d["levels"][l]["decoy_xfer"] or 0 for l in levels]
        fig, ax = plt.subplots(figsize=(3.3, 2.5))
        ax.plot(rec, util, "o-")
        for l, x, y in zip(levels, rec, util):
            ax.annotate(l, (x, y), textcoords="offset points", xytext=(4, 4))
        ax.set_xlabel("recovery rate (lower = more private)")
        ax.set_ylabel("decoy-transfer (utility)")
        fig.tight_layout(); fig.savefig(os.path.join(HERE, "tradeoff.pdf"))
        print("wrote tradeoff.pdf")

    # fig:coverage -- measured FRR vs target alpha
    pout = os.path.join(HERE, "results_output.json")
    if os.path.exists(pout):
        d = json.load(open(pout))
        a = [c["alpha"] for c in d["coverage_curve"]]
        frr = [c["frr"] for c in d["coverage_curve"]]
        fig, ax = plt.subplots(figsize=(3.3, 2.5))
        ax.plot(a, a, "k--", label="target")
        ax.plot(a, frr, "o-", label="measured")
        ax.set_xlabel(r"target $\alpha$"); ax.set_ylabel("measured false-rejection")
        ax.legend()
        fig.tight_layout(); fig.savefig(os.path.join(HERE, "coverage.pdf"))
        print("wrote coverage.pdf")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
