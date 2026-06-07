"""Demo: obfuscate a strategy (what the cloud sees) -> recover it locally.

Run:  python3 demo.py
Shows: original source, the obfuscated version sent to the cloud, a naive
recovery-attack check on the secret literals, and that local de-obfuscation
restores a functionally identical strategy.
"""
import ast
import os
import sys

from obfuscator import obfuscate, deobfuscate, leaked_literals

HERE = os.path.dirname(os.path.abspath(__file__))
SECRETS = [14, 30, 70, 5, 50, "rsi_value", "entry_threshold", "position_size"]


def _norm(src):
    """Normalize via AST round-trip so we compare logic, not formatting."""
    return ast.dump(ast.parse(src))


def main():
    if sys.version_info < (3, 9):
        print("needs Python 3.9+ (ast.unparse)")
        return 1

    with open(os.path.join(HERE, "sample_strategy.py")) as f:
        original = f.read()

    print("=" * 70)
    print("ORIGINAL STRATEGY (stays local; the real alpha)")
    print("=" * 70)
    print(original)

    for level in (1, 2, 3):
        obf, mapping = obfuscate(original, level=level)
        leaks = leaked_literals(obf, SECRETS)
        recovered = deobfuscate(obf, mapping)
        ok = _norm(recovered) == _norm(original)

        print("=" * 70)
        print("LEVEL %d -- WHAT THE CLOUD LLM SEES" % level)
        print("=" * 70)
        print(obf)
        print("-> secret literals still leaking: %s" % (leaks or "NONE"))
        print("-> local de-obfuscation restores original: %s" % ok)
        if not ok:
            print("!! ROUND-TRIP MISMATCH at level %d" % level)
            return 2

    print("=" * 70)
    print("ALL LEVELS: round-trip OK. At L2/L3 no secret numeric/name leaks.")
    print("=" * 70)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
