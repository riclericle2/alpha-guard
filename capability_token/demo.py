"""Demo: issue a scoped token, then verify in/out-of-scope and expired orders.

Run:  python3 demo.py
"""
from collections import namedtuple

from captoken import issue, verify

Order = namedtuple("Order", ["asset", "side", "size"])
KEY = b"demo-issuer-secret-key"


def main():
    t0 = 1_000_000.0
    scope = {"asset": "AAPL", "side": 1, "max_size": 200.0}
    tok = issue(scope, ttl_seconds=60, key=KEY, now=t0)

    cases = [
        ("valid in-scope order",      Order("AAPL", 1, 50.0),  t0 + 10, True),
        ("oversize (300 > 200)",      Order("AAPL", 1, 300.0), t0 + 10, False),
        ("wrong asset (TSLA)",        Order("TSLA", 1, 50.0),  t0 + 10, False),
        ("wrong side (short)",        Order("AAPL", -1, 50.0), t0 + 10, False),
        ("expired (t0+120s)",         Order("AAPL", 1, 50.0),  t0 + 120, False),
    ]

    print("=" * 60)
    print("Capability token: AAPL long, max 200, TTL 60s")
    print("=" * 60)
    all_ok = True
    for name, order, now, want in cases:
        ok, reason = verify(tok, order, KEY, now=now)
        good = (ok == want)
        all_ok &= good
        print("[%s] %-26s -> %-5s (%s)" %
              ("PASS" if good else "FAIL", name, ok, reason))

    # tamper check
    forged = tok[:-2] + ("aa" if not tok.endswith("aa") else "bb")
    ok, reason = verify(forged, Order("AAPL", 1, 50.0), KEY, now=t0 + 10)
    all_ok &= (not ok)
    print("[%s] %-26s -> %-5s (%s)" %
          ("PASS" if not ok else "FAIL", "tampered signature", ok, reason))

    print("=" * 60)
    print("self-consistency: %s" % ("OK" if all_ok else "CHECK"))
    return 0 if all_ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
