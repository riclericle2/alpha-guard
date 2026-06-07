"""A sample systematic strategy: a replayable function of public state.

Maps to the paper's premise (sec:sgea): the strategy is the trusted ground
truth. Here S(state) -> Order, sizing with signal strength. Pure stdlib.
"""
import random
from collections import namedtuple

Order = namedtuple("Order", ["asset", "side", "size"])  # side in {+1, -1}

ASSET = "AAPL"
BASE_SIZE = 50.0


def strategy(state):
    """The real alpha: long if signal>=0 else short; size scales with |signal|."""
    sig = state["signal"]
    side = 1 if sig >= 0 else -1
    size = BASE_SIZE * min(abs(sig), 2.0)
    return Order(ASSET, side, size)


def gen_states(n, seed=0):
    rng = random.Random(seed)
    return [{"signal": rng.uniform(-2.0, 2.0)} for _ in range(n)]


def legit_order(order, rng, jitter=0.05):
    """A legitimate execution: same asset/side, size within a small jitter band
    (timing/rounding noise) --- this is the benign variability conformal calibrates."""
    return order._replace(size=order.size * (1.0 + rng.uniform(-jitter, jitter)))
