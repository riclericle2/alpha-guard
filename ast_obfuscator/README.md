# ast_obfuscator — behavior-preserving decoy obfuscation (input end)

Maps to the paper section *Behavior-Preserving Decoy Obfuscation* (`sec:decoy`).
Hides a quant strategy's sensitive identifiers, numeric parameters, and
docstrings behind decoys before code is sent to a cloud LLM, while keeping a
local reversible mapping so the trader recovers the real strategy.

## Files
- `obfuscator.py` — `obfuscate(src, level)`, `deobfuscate(obf, mapping)`,
  `leaked_literals(obf, secrets)` (structural recovery-attack check).
- `sample_strategy.py` — a sample strategy with known secret params (14, 30, 70,
  5, 50 and indicator/param names) as ground truth.
- `demo.py` — obfuscate → recovery check → de-obfuscate round-trip, for L1–L3.

## Run
```bash
python3 demo.py   # Python 3.9+ (uses ast.unparse); zero dependencies
```

## Levels
- **L1**: rename sensitive identifiers + strip docstrings (numbers still leak).
- **L2**: L1 + replace sensitive numeric parameters with type-preserving decoys.
- **L3**: L2 + rename all non-builtin identifiers.

## Notes / limitations
- `ast.unparse` drops comments; docstrings are placeholdered and restored locally.
- Structure-preserving **semantic** obfuscation — NOT encryption/homomorphic;
  confidentiality is empirical (a cloud model may still infer intent from
  structure). General string literals (e.g., tickers) and import-level leakage
  are future work.
