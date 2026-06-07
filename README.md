# Prototype — Zero-Trust Framework for Financial LLM Agents

Minimal, runnable reference implementation for the paper. Each component maps to
one selling point; see the table below. Pure Python standard library where
possible, so the core really runs (running it = a check that the mechanism is
self-consistent).

## Paper ↔ code mapping

| Paper part | Code | Status |
|---|---|---|
| §Behavior-Preserving Decoy Obfuscation (`sec:decoy`) | `ast_obfuscator/` | ✅ runnable |
| §Strategy-Grounded Execution Authorization (`sec:sgea`) + §Calibrated Envelope (`sec:envelope`) | `sgea/` | ✅ runnable |
| §Adversarial Analysis (`sec:adversary`) | `sgea/` `TrajectoryGuard` | ✅ runnable |
| §Capability-Token Lifecycle (`sec:captoken`) | `capability_token/` | ✅ runnable |
| §Verifiable Data-Handling Transparency (`sec:transparency`) | `transparency/contracts/` | 📄 stub (code only) |
| Benchmark — alpha-recovery + injection sets (Eval) | `attacks/` | ✅ e2e runnable (recovery needs API) |
| End-to-end pipeline (obfuscate + SGEA + token) | `attacks/e2e_demo.py` | ✅ runnable |

## Run

```bash
cd ast_obfuscator && python3 demo.py
```

Shows the original strategy (local), what the cloud LLM sees at obfuscation
levels L1–L3, a structural recovery-attack check on the secret literals, and
that local de-obfuscation restores a functionally identical strategy.

## Honesty / scope

- This is a **research prototype, not investment advice.**
- Decoy obfuscation is **structure-preserving semantic obfuscation — not
  encryption, not homomorphic.** Confidentiality is empirical.
- The released benchmark numbers (when added) reproduce **trends**; absolute
  figures are tied to the stated environment, not presented as a live record.

## License

Apache-2.0 (see `LICENSE`).
