"""Short-lived, scoped capability tokens (Paper 3, output end).

Maps to sec:captoken. Replaces a long-lived broker API key with an HMAC-signed
token whose SCOPE is bound to the authorized strategy envelope (asset, side,
max size, expiry). A hijacked agent cannot place an order outside the token's
scope, and the token expires. Pure stdlib (hmac/hashlib/base64/json/time).

NOTE: HMAC here assumes a single trusted issuer holding the secret key. The
multi-party / no-trusted-issuer setting is the optional on-chain transparency
layer (sec:transparency), not this file.
"""
import base64
import hashlib
import hmac
import json
import time


def _b64(data):
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _unb64(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def issue(scope, ttl_seconds, key, now=None):
    """scope = {asset, side, max_size}; returns a signed token string."""
    now = time.time() if now is None else now
    payload = {
        "asset": scope["asset"],
        "side": scope["side"],
        "max_size": scope["max_size"],
        "exp": now + ttl_seconds,
    }
    body = _b64(json.dumps(payload, sort_keys=True).encode())
    sig = _b64(hmac.new(key, body.encode(), hashlib.sha256).digest())
    return body + "." + sig


def verify(token, order, key, now=None):
    """Return (ok, reason). Checks signature, expiry, and order-in-scope."""
    now = time.time() if now is None else now
    try:
        body, sig = token.split(".")
    except ValueError:
        return False, "malformed"
    expected = _b64(hmac.new(key, body.encode(), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, expected):
        return False, "bad signature"
    payload = json.loads(_unb64(body))
    if now > payload["exp"]:
        return False, "expired"
    if order.asset != payload["asset"]:
        return False, "asset out of scope"
    if order.side != payload["side"]:
        return False, "side out of scope"
    if abs(order.size) > payload["max_size"]:
        return False, "size over cap"
    return True, "ok"
