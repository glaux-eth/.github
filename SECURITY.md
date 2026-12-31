# Security policy

All releases, prototypes and deployments are **unaudited**. Glaux account deployments are for testnet use only. Use test keys only. **Do not use real funds.**

## Report a vulnerability

Email `glaux-eth@protonmail.com` or use **Report a vulnerability** in the affected repository’s Security tab when available.
Include the repository, commit or release tag, observed impact and steps to reproduce with synthetic inputs. For a deployed contract, include the chain ID and contract address.
Keep the details private while coordinating disclosure with the maintainer.

## Frozen core

A freeze identifies the code set aside for review. Independent security audits remain pending.

| Repository | Frozen scope |
| --- | --- |
| `glaux` | The frozen `v0.6.0` k1 core remains live on four Sepolia testnets (`canonical: false`). Its six contracts are `GlauxAccount`, `GlauxCold`, `GlauxChecks`, `GlauxEntry`, `GlauxSlhVerifier` and `P256Verifier`. Glaux `v0.15.0` includes the local, undeployed k2 core candidate (`canonical: false`). `GlauxSlhVerifier.sol` is unchanged. |
| `slh-dsa-verifier` | The `v0.1.0` standalone verifier and its interface, `GlauxSlhVerifier.sol` and `ISlhDsaVerifier.sol`. Both are unchanged in `v0.2.0`; the optional ERC-7913 adapter and npm helpers sit outside the frozen scope. |
| [pq-stark-prover](https://github.com/glaux-eth/pq-stark-prover) | The historical Rust prover and Solidity verifier core is tagged at `v0.3.1`, including the v1 batch proof implementation. The `v0.3.1` Solidity verifier (`contracts/src/`) is unchanged in `v2.0.0`. The frozen scope excludes later quorum work such as `Fp4Compact128 V2` and its helpers. `v1.2.0` rewrote `QuorumFp4WindowEval` (`22,464 B`). |

## Experimental code and integrations

Please report issues in these components too. Each requires separate review.

- **Glaux** ships opt-in contracts in `glaux/src/modules/` and `glaux/src/upgrades/`. Modules are off by default and intended for local test benches only. Spending policies and freezes apply only to calls routed through the relevant module. The core keys retain their authority.
- **SLH-DSA integrations** include the npm package, adapters and example contracts outside the frozen verifier scope.
- **STARK research** includes `pq-stark-prover/quorum/`, `pq-stark-prover/fp4/` and `pq-stark-prover/lean-sphincs/`. The historical Ethereum Mainnet verifier and aggregator demonstrate batch verification only. Do not rely on them to authorize transfers or upgrades.
- **Quorum verification in `pq-stark-prover`** covers `SLH-DSA-SHA2-128s`, `leanSPHINCS-160`, `Falcon-512`, `ML-DSA-65` and stateful `leanXMSS` through direct Solidity and recursive STARK L2 verifiers with draft ERC-8569 `IQuorumVerifier` adapters. `leanXMSS` requires a fresh epoch for every signature under a given public key. Calendar-SHRINCS was retired in `v2.0.0`. Scheme ID `0x05` and its L2 program ID are reserved.
- **Standalone EIP-8288 draft adapter** supports `no_std` and covers four pinned draft profiles with `211` offline vectors. The proof-frame profile delegates aggregate verification to a backend. [Prover security policy](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/SECURITY.md#scope-v200)
