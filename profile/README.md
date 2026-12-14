<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="540" />
  </picture>
</p>

# Glaux

**Personal Ethereum smart accounts, standalone FIPS 205 `SLH-DSA` verifiers, and transparent post-quantum STARK aggregation—running on today's EVM with no hard fork required.**

> **Status.** Glaux `v0.9.0` and all listed deployments and packages are reference candidates for testing (`canonical: false`). External security audit and network qualification are pending; do not use them to hold real funds. See [`SECURITY.md`](../SECURITY.md) for disclosure.

## Why Glaux exists

True self-custody for an individual has long been stuck in a painful trade-off between real security and everyday convenience. Seed phrases are genuinely secure, yet deeply inconvenient in practice: active holders separate funds across multiple wallets (daily, experimental, savings), and writing down, splitting, duplicating, and storing physical seeds across separate locations turns extreme security into an operational weakness. Faced with that burden, most people either cut corners (pasting full seeds into a password manager or one sheet of paper) or move back to exchanges and ETFs—losing the core point of self-custody and decentralization.

Existing smart-account categories remove the seed phrase, yet typically introduce another structural compromise (see the [full wallet comparison](https://github.com/glaux-eth/glaux/blob/main/docs/comparison.md)):

| Account category | What it makes easier | Structural compromise |
| --- | --- | --- |
| Single-owner or `1-of-n` passkey account | One credential signs effortlessly. | One compromised passkey can drain the entire balance and, in some designs, upgrade the account. |
| EIP-7702 delegated EOA | Adds smart-account features to an existing EOA. | The original `secp256k1` private key stays permanent root authority and can override any policy or multisig. |
| Service-cosigned, MPC, or enclave wallet | Smooth onboarding backed by a provider. | A backend outage, censorship, or shutdown can block or delay sovereign recovery. |
| Chain-bound multisig | Enforces a real on-chain threshold per chain. | Key rotations happen per chain—retiring keys on one network leaves them active elsewhere, or strands funds once discarded. |

## How Glaux works

Glaux embraces convenience without ever surrendering your way out. Every account is an immutable `CREATE2` smart account with no administrator, no vendor cosigner, no protocol fee, and no underlying EOA root key—controlled by **any 2 of 3 or 2 of 4 equal, independent classical keys** (or **2 to 4 `SLH-DSA-SHA2-128s` keys** directly from block 0):

- **Your backup becomes public data, not a secret.** Lose a device, and any two surviving keys replace it at the same address. Off-device backup reduces to your account address or creation record (`BirthSegment`), and any compatible client can rebuild published state from chain logs and calldata without the original app or a project server. Verify addresses and creation proofs offline with `verify_address.py --proofs all` or `@glaux-eth/sdk` (`verifyAddressClaim`).
- **One account, every personal setup.** Mix phone secure elements, synced passkeys, roaming FIDO2 security keys (such as YubiKeys), and hardware or software wallets freely—from effortless daily mobile access (`A+B`) paired with an offline exit pair (`C+D`), to a zero-seed vault on 4 offline security keys, to a cypherpunk multi-seed hardware setup, to a native `100% PQ-only` vault (`n = 0`). *(If one unlocked phone or sync account can trigger both `A` and `B`, they form a single compromise domain; pair with `GlauxClassicalPolicyModule` for daily spending limits, delays, and emergency freeze.)*
- **One address across networks and atomic untouched-chain recovery.** Sign key changes once without a chain ID; on an untouched network holding funds, `GlauxEntry` + `updateAndSpend` deploy the clone, replay ordered rotations, and spend with your current keys atomically when the trail fits the chain's transaction gas limit (longer histories can be chunked).
- **Works on today's EVM and built to last over decades.** Every core path runs on unmodified Ethereum L1 and EVM L2s today (`ecrecover`, `SHA-256`, `0x100` P-256 with pinned software fallback). ERC-7579 and spending policies are **off by default**, protected by an 8-slot core return guard, an `O(1)` kill-switch independent of `onUninstall`, and EIP-7702 (`0xef0100`) target rejection. Two current `SLH-DSA-SHA2-128s` reserve keys (`m >= 2`) can permanently retire classical curves (`MIGRA`) or authorize a code-hash-pinned core upgrade (`SEL_UPGRADE`) at the same address.

## Current stack (`v0.9.0` + post-`v0.9.0` STARK and EIP-7851 work)

Release [`v0.9.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.9.0) keeps the six `v0.6.0` core contracts frozen and expands the [opt-in `src/modules/` suite](https://github.com/glaux-eth/glaux#opt-in-contracts) (off by default): pre-`MIGRA` anti-theft policies (`GlauxClassicalPolicyModule`), hardened `MODE_PQ` daily and policy modules, L1→L2 Merkle-Patricia keystore proofs, `IPostQuantumAccount` introspection (`ERC-8549` draft), and transparent STARK/FRI batch validation. Since `v0.9.0`, `main` also adds [`Poseidon2DeepFriBatchVerifier`](https://github.com/glaux-eth/glaux/blob/main/docs/poseidon2-deep-fri.md) (`11,225 B` Prague=Osaka runtime, `1.02–1.73M` direct verify gas, zero pairings) and opt-in same-address EOA-to-PQ migration modules targeting draft `EIP-7851` (`0xA7`) and `EIP-8151` (`Glaux7851Migration`, `127 B` `0xA7` shell, `Glaux8151VouchModule`, `Glaux7851AccountFactsLens`).

## Repositories

| Repository | Scope | Current status |
| --- | --- | --- |
| [`glaux-eth/glaux`](https://github.com/glaux-eth/glaux) | Smart account core, opt-in `src/modules/` suite (including `EIP-7851`/`EIP-8151` migration and `Poseidon2DeepFriBatchVerifier`), Python verification/recovery/STARK tools, and [`@glaux-eth/sdk`](https://www.npmjs.com/package/@glaux-eth/sdk) | [`v0.9.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.9.0) release + `main`: 6 frozen `v0.6.0` core contracts, `34` contracts pinned in `codehash.lock` (`canonical: false`, Prague=Osaka), `100%` LCOV branch coverage across `src/`, `33/33` strict Osaka `GlauxSize`, `1,051` SDK tests |
| [`glaux-eth/slh-dsa-verifier`](https://github.com/glaux-eth/slh-dsa-verifier) | Standalone, zero-dependency Solidity verifier for Pure `SLH-DSA-SHA2-128s` (`2,058 B` runtime, zero storage, `SHA-256` precompile only) | `v0.1.0`; byte-identical to `glaux` `v0.4.0`–`v0.9.0`, tested against NIST ACVP vectors |
| [`glaux-eth/fips205-evm-bench`](https://github.com/glaux-eth/fips205-evm-bench) | Reproducible conformance and gas benchmark kit for `GlauxPure`, Circle Arc `ArcIPQ`, `Draft8538Raw`, and optional external implementations (`E0Compact`) | `140` vectors, `1,260` comparisons across Prague and Osaka, `0` unexplained disagreements, `68` EIP-8538 vectors |
| [`glaux-eth/pq-stark-prover`](https://github.com/glaux-eth/pq-stark-prover) | Zero-dependency Rust STARK prover (`Goldilocks`, `Poseidon2-8`, 62-column AIR for stateless `P2SPX-C-GL8-128s`, `FRI-16`) and on-chain Solidity verifier (`P2SpxBatchVerifier` + `P2SpxAirEval`) | End-to-end on `main`: `14,264 B` + `9,482 B` byte-identical Prague/Osaka runtimes, `675–749 µs` native verify, `6.22–6.90M` direct EVM verify gas, `70/70` Foundry tests including 4 real `V1` proofs and ERC-4337 v0.7 E2E |
| [`glaux-eth/pq-compact-module`](https://github.com/glaux-eth/pq-compact-module) | Experimental Falcon-512 daily spending for `MODE_PQ` accounts (`CompactModuleV2`, `CompactKeyRegistry`, SHAKE/Keccak verifiers) | Frozen benchmark reference, off by default, separate from the core |

## Testnet candidate deployments (`canonical: false`)

The 2026-12-10 **`v0.4.0`** broadcast deployed six deterministic `CREATE2` contracts (`F`, `V`, `C`, `R`, `I`, `Entry`) with matching addresses and runtime code hashes on **Arbitrum Sepolia** (`421614`), **Base Sepolia** (`84532`), and **Ethereum Sepolia** (`11155111`). The [2026-12-14 probes](https://github.com/glaux-eth/glaux/blob/main/docs/pq-aa-matrix.md) checked both verifiers on all three networks; their runtime bytecode remains unchanged through `v0.9.0`:

- `P256Verifier` (`F`) at `0xA8Aa7d6525aB427D1A4a51cE2a4b2ad7D97d6EF3`
- `GlauxSlhVerifier` (`V`) at `0x8E54Ce06A80620061bf0c54251F5F888b800CAf9`

The remaining `v0.6.0` core contracts are unbroadcast. The candidate manifest covers only the six shared contracts; `codehash.lock` also pins the opt-in contracts.

## Background and contact

- Technical writeup: [A standalone SLH-DSA verifier and a dormant post-quantum reserve for Ethereum accounts](https://ethresear.ch/t/a-standalone-slh-dsa-verifier-and-a-dormant-post-quantum-reserve-for-ethereum-accounts/26347) (`ethresear.ch`)
- Community discussion: [Dormant SLH-DSA reserve, MIGRA, live 3-Sepolia candidate, and ERC-4337/ERC-7562 limits in glaux v0.4.0](https://ethereum-magicians.org/t/dormant-slh-dsa-reserve-migra-live-3-sepolia-candidate-and-erc-4337-erc-7562-limits-in-glaux-v0-4-0/30722) (Ethereum Magicians)
- Discussions: [glaux-eth Discussions](https://github.com/orgs/glaux-eth/discussions)
- Security disclosures: report privately via the repository's GitHub Security Advisories or email `glaux-eth@protonmail.com`

---

Created and maintained by Samuele Martinalli ([@bernalli](https://github.com/bernalli)).
