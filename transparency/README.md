# transparency — verifiable data-handling accountability (optional, multi-party)

Maps to *Verifiable Data-Handling Transparency (Multi-Party Setting)*
(`sec:transparency`). A public smart contract where the operator commits its
data-handling policy and anchors hashes of what the gateway did; sensitive
records stay off-chain.

## Files
- `contracts/Transparency.sol` — reference **stub** (not audited, not deployed
  here). `commitPolicy`, `anchor(kind, hash)` for {obfuscated upload, recorded
  data categories, faithful execution}, optional `depositStake` /
  `disputeAndSlash`.

## Status
Code only — not runnable in this repo without a Solidity toolchain
(e.g., Foundry/Hardhat). Compilation/deployment is left to the artifact release.

## Honesty
- Proves what the **operator's gateway** recorded/sent; cannot enforce or
  observe a third-party cloud LLM's internal retention.
- Justified only under multi-party distrust; in single-user mode a signed log
  suffices and the chain is omitted.
- `disputeAndSlash` verification is reveal-and-verify; a succinct (ZK) proof is
  future work.
