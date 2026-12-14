<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="540" />
  </picture>
</p>

# Glaux

Ethereum smart account with a dormant [FIPS 205](https://doi.org/10.6028/NIST.FIPS.205) (`SLH-DSA-SHA2-128s`) post-quantum reserve, native `100% PQ-only` birth (`n = 0`), opt-in ERC-7579 modularity (`Glaux7579Adapter`, OFF by default), chain-agnostic migration (`MIGRA`), and a user-controlled post-quantum-only core upgrade channel (`Specification §8`).

Holders authorize everyday spending with classical keys (`secp256k1`, `P-256`, or `WebAuthn`) at zero ongoing post-quantum verification overhead—or initialize directly in `MODE_PQ` from block 0 (`n = 0`)—while keeping two-key hash-based recovery, module kill-switch control (`O(1)` quorum epoch/module rotation), and upgrade authority committed inside the `CREATE2` address across chains. No global admin keys exist.

> **Unaudited pre-release (`canonical: false`).** All listed deployments and packages are experimental and for testing only. Do not use them for real funds.

## Repositories

| Repository | Scope | Current status |
| --- | --- | --- |
| [`glaux-eth/glaux`](https://github.com/glaux-eth/glaux) | Flagship smart account monorepo: core contracts (`GlauxAccount`, `GlauxCold`, `GlauxChecks`, `GlauxEntry`), opt-in modules (`Glaux7579Adapter` `1.1.0`, `FalconSessionValidator`, `StarkBatchAggregator`, `GlauxPqDailyModule`, `GlauxPqPolicyModule`), Python oracle/recovery/verification CLI, and [`@glaux-eth/sdk`](https://www.npmjs.com/package/@glaux-eth/sdk) | `v0.8.0` unaudited pre-release (`16bd087e`; 6 frozen `v0.6.0` core contracts unchanged; 5 opt-in `src/modules/` contracts OFF by default, `634/634` `100%` LCOV branch coverage, `764/764` SDK tests, unbroadcast `chains` in candidate manifest); `v0.4.0` broadcast live on 3 Sepolia testnets (`2026-12-10`); [`@glaux-eth/sdk@0.1.0-alpha.0`](https://www.npmjs.com/package/@glaux-eth/sdk) on npm (`0.8.0` in repo) |
| [`glaux-eth/slh-dsa-verifier`](https://github.com/glaux-eth/slh-dsa-verifier) | Standalone, zero-dependency Pure `SLH-DSA-SHA2-128s` Solidity verifier (`127` SLOC, `2,058 B` runtime, zero storage, `forge install glaux-eth/slh-dsa-verifier`) | `v0.1.0` unaudited release; byte-identical to `glaux` `v0.4.0`–`v0.8.0`; `18/18` Prague and Osaka tests passing; Safe, EIP-7702, ERC-7579, and precompile examples; `AUDIT_REQUEST.md` |
| [`glaux-eth/fips205-evm-bench`](https://github.com/glaux-eth/fips205-evm-bench) | Reproducible 3-transport EVM conformance and gas kit (`GlauxPure`, Circle Arc `ArcIPQ`, `Draft8538Raw` / `EIP-8538`) + fixed `ArcDualPathSlhVerifier` (`make reproduce`) | `106` vectors, `954` comparisons across Prague and Osaka, `0` unexplained disagreements; `55` canonical EIP-8538 vectors (`python/export_eip8538_vectors.py`) |
| [`glaux-eth/pq-compact-module`](https://github.com/glaux-eth/pq-compact-module) | Experimental, **off-by-default** Falcon-512 everyday spending module (`CompactModuleV2`, `CompactKeyRegistry`) and SHAKE/Keccak verifiers for `ANCHORED \| MODE_PQ` Glaux accounts | Experimental, unaudited, separate from the frozen `glaux v0.6.0`–`v0.8.0` core; `6/6` CI checks passing |

## Testnet candidate deployments (`canonical: false`)

The `v0.4.0` candidate broadcast (`2026-12-10`) deploys six deterministic `CREATE2` contracts (`F`, `V`, `C`, `R`, `I`, `Entry`) with identical addresses and runtime code hashes on **Arbitrum Sepolia** (`421614`), **Base Sepolia** (`84532`), and **Ethereum Sepolia** (`11155111`). `P256Verifier` (`F`, `0xA8Aa7d6525aB427D1A4a51cE2a4b2ad7D97d6EF3`) and `GlauxSlhVerifier` (`V`, `0x8E54Ce06A80620061bf0c54251F5F888b800CAf9`) are unchanged through `v0.8.0`; the remaining frozen `v0.6.0` (`d7dfcb46`)–`v0.8.0` (`16bd087e`) candidate contracts are pinned in `codehash.lock` and `deploy/glaux-k1-testnet-candidate.json` for local verification and audit intake and have not yet been broadcast.

## Background and contact

- Technical writeup: [A standalone SLH-DSA verifier and a dormant post-quantum reserve for Ethereum accounts](https://ethresear.ch/t/a-standalone-slh-dsa-verifier-and-a-dormant-post-quantum-reserve-for-ethereum-accounts/26347) (`ethresear.ch`)
- Community discussion: [Dormant SLH-DSA reserve, MIGRA, live 3-Sepolia candidate, and ERC-4337/ERC-7562 limits in glaux v0.4.0](https://ethereum-magicians.org/t/dormant-slh-dsa-reserve-migra-live-3-sepolia-candidate-and-erc-4337-erc-7562-limits-in-glaux-v0-4-0/30722) (Ethereum Magicians)
- Security disclosures: report privately via the repository's GitHub Security Advisories or email `glaux-eth@protonmail.com`
