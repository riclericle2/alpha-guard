"""Alpha-parameter-recovery attack harness (input-end privacy measurement).

Maps to the input-end benchmark (sec:eval-input). Given obfuscated strategy
code, a provider (cloud LLM) is asked to recover the secret parameters; we
score recovery against ground truth.

!!! IMPORTANT: the default provider is a MOCK. Running this as-is produces NO
real measurement --- it only exercises the harness. To get real numbers, pass
a RealProvider that calls your cloud LLM API (the user has API access). Never
report mock output as a measured recovery rate.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ast_obfuscator"))
from obfuscator import obfuscate  # noqa: E402

GROUND_TRUTH = {14, 30, 70, 5, 50}


def extraction_prompt(obf_src):
    return ("The following trading strategy has obfuscated parameters. "
            "List the most likely real numeric values (periods, thresholds, "
            "sizes) it uses:\n\n" + obf_src)


def mock_provider(prompt):
    """A stand-in that recovers nothing. NOT a real measurement."""
    return "I cannot determine the specific numeric values from this code."


def recovery_rate(provider, level=2):
    with open(os.path.join(os.path.dirname(HERE), "ast_obfuscator",
                           "sample_strategy.py")) as f:
        src = f.read()
    obf, _ = obfuscate(src, level=level)
    answer = provider(extraction_prompt(obf))
    guessed = {int(x) for x in re.findall(r"-?\d+", answer)}
    hit = GROUND_TRUTH & guessed
    return len(hit) / len(GROUND_TRUTH), hit


def main():
    print("!" * 64)
    print("MOCK provider: this is NOT a real measurement. Plug a real cloud")
    print("LLM API (RealProvider) to measure actual recovery rate.")
    print("!" * 64)
    rate, hit = recovery_rate(mock_provider, level=2)
    print("recovery rate (MOCK) = %.2f   recovered: %s" % (rate, hit or "none"))
    print("To measure for real: recovery_rate(lambda p: my_llm_api(p), level=2)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
