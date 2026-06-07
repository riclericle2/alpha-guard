"""Strategy-Grounded Execution Authorization: the calibrated envelope.

Maps to sec:envelope (Hard Kernel 1: conformal false-rejection bound) and
sec:adversary (Hard Kernel 2: trajectory budget). Pure stdlib.

NOTE (advisor-verify): split-conformal coverage assumes exchangeability, which
market data violates; a production version needs adaptive conformal inference.
This prototype demonstrates the mechanism and the calibration on i.i.d. draws.
"""
import math

BIG = 1e9  # asset/side mismatch -> effectively infinite nonconformity


def score(strategy_order, proposed):
    """Nonconformity of a proposed order vs what the strategy would do."""
    if proposed.asset != strategy_order.asset or proposed.side != strategy_order.side:
        return BIG
    denom = max(abs(strategy_order.size), 1.0)
    return abs(proposed.size - strategy_order.size) / denom


def calibrate(cal_scores, alpha):
    """Split-conformal threshold q-hat at level alpha (false-rejection <= alpha)."""
    n = len(cal_scores)
    s = sorted(cal_scores)
    k = min(math.ceil((n + 1) * (1.0 - alpha)), n)
    return s[k - 1]


def admit(qhat, sc):
    return sc <= qhat


class TrajectoryGuard:
    """Hard Kernel 2: bound cumulative signed exposure so a salami sequence of
    individually in-envelope orders cannot drift the book past budget B."""

    def __init__(self, budget):
        self.budget = budget
        self.net = 0.0

    def allow(self, order):
        nxt = self.net + order.side * order.size
        if abs(nxt) > self.budget:
            return False
        self.net = nxt
        return True
