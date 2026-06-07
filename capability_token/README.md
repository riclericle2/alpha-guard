# capability_token — short-lived scoped tokens (output end)

Maps to *Capability-Token Lifecycle* (`sec:captoken`). Replaces a long-lived
broker API key with an HMAC-signed token whose scope (asset, side, max size,
expiry) is bound to the authorized strategy envelope.

## Files
- `captoken.py` — `issue(scope, ttl, key)`, `verify(token, order, key, now)`.
- `demo.py` — issue an `AAPL long, max 200, TTL 60s` token; verify in-scope vs
  oversize / wrong-asset / wrong-side / expired / tampered orders.

## Run
```bash
python3 demo.py     # pure stdlib (hmac, hashlib, base64, json, time)
```

## Notes
- Named `captoken.py` (not `token.py`) to avoid shadowing the stdlib `token`.
- HMAC assumes a single trusted issuer. The no-trusted-issuer / multi-party
  setting is the optional on-chain transparency layer (`sec:transparency`).
