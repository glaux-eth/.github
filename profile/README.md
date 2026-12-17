<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="540" />
  </picture>
</p>

# Glaux

**Personal Ethereum smart accounts, standalone FIPS 205 `SLH-DSA` verifiers, and transparent post-quantum STARK aggregation—built for today's & tomorrow's EVM, running today with no hard fork required.**

> **Status.** Glaux `v0.11.0` and all listed deployments and packages are reference candidates for testing (`canonical: false`). External security audit and network qualification are pending; do not use them to hold real funds. See [`SECURITY.md`](https://github.com/glaux-eth/.github/blob/main/SECURITY.md) for disclosure.
>
> - **Audit-ready core (`v0.6.0` `d7dfcb46` + [`slh-dsa-verifier`](https://github.com/glaux-eth/slh-dsa-verifier) `v0.1.0`):** Six frozen `CREATE2` contracts (`GlauxAccount`, `GlauxCold`, `GlauxChecks`, `GlauxEntry`, `GlauxSlhVerifier`, `P256Verifier`) and candidate manifest (`canonical: false`), unchanged since `v0.6.0` and ready for independent external audit.
> - **Experimental R&D (off by default, outside core audit scope):** Opt-in `src/modules/` and `src/upgrades/` contracts (ERC-7579 adapter & classical policy validator, `GlauxCoreReplacementV2`, policy/daily/keystore/L1-to-L2 oracle/lens modules, relayable EIP-8151 vouches, FRI/Poseidon2 STARK experiments, draft `EIP-7851`/`EIP-8151` EOA migration) and companion [`glaux-eth/pq-stark-prover`](https://github.com/glaux-eth/pq-stark-prover).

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
- **Works on today's EVM and built to last over decades.** Every core path runs on unmodified Ethereum L1 and EVM L2s today (`ecrecover`, `SHA-256`, `0x100` P-256 with pinned software fallback). Core `MIGRA`, `pqSpend`, `pqCert`, `SEL_UPGRADE`, and post-quantum creation run on the **native transaction path** (`GlauxEntry` or direct account calls), not as ERC-4337 UserOperations; they are therefore not subject to ERC-7562's `8,192 B` UserOp size limit or `500,000` verification-gas cap. ERC-7579 and spending policies are **off by default**, protected by an 8-slot core return guard, an `O(1)` kill-switch independent of `onUninstall`, and EIP-7702 (`0xef0100`) target rejection. Two current `SLH-DSA-SHA2-128s` reserve keys (`m >= 2`) can permanently retire classical curves (`MIGRA`) or authorize a code-hash-pinned core upgrade (`SEL_UPGRADE`) at the same address.

## Current stack (`v0.11.0`)

Release [`v0.11.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.11.0) keeps the six `v0.6.0` core contracts frozen (audit-ready core) and packages the [experimental opt-in `src/modules/` and `src/upgrades/` suite](https://github.com/glaux-eth/glaux#opt-in-contracts-experimental-rd-off-by-default) (off by default): `GlauxClassicalPolicyValidator` (ERC-7579 validator + hook inside `Glaux7579Adapter`, `24,466 B`), `GlauxCoreReplacementV2` (`SEL_UPGRADE` target with pluggable `IPqCoreVerifier`, `17,989 B`), pre-`MIGRA` and `MODE_PQ` policy modules with role-isolated defensive fee rings, OP Stack and Arbitrum L1-to-L2 state root oracles (`GlauxL1Header`, `GlauxOpStackL1StateRootOracle`, `GlauxArbitrumL1StateRootOracle`), `IPostQuantumAccount` introspection ([`ethereum/ERCs PR #2327`](https://github.com/ethereum/ERCs/pull/2327)), idempotent `StarkBatchAggregator` (`SCHEME_ID` `1` and `3`), same-address EOA-to-PQ migration modules targeting draft `EIP-7851` (`0xA7`) and `EIP-8151` (`Glaux7851Migration`, `Glaux8151VouchModule` with `IRelayableVouches`, hardened `Glaux7851AccountFactsLens` consuming all 9 `ethereum/EIPs#12921` detector cases), and `@glaux-eth/sdk` `0.11.0` with stealth-receive (`ERC-5564`/`6538`/`8441`), eager `migra`/`upgrade` fan-out, and cross-tool anti-equivocation sign journals.

## Repositories

| Repository | Maturity | Scope | Current status |
| --- | --- | --- | --- |
| [`glaux-eth/glaux`](https://github.com/glaux-eth/glaux) | Audit-ready core + experimental modules | Personal smart accounts with [`@glaux-eth/sdk`](https://github.com/glaux-eth/glaux/tree/main/sdk). Limit an agent’s daily spending with the [Agent Pocket recipe](https://github.com/glaux-eth/glaux/blob/main/docs/recipes/agent-pocket.md) or test recovery after key loss with the [`2-of-4` survival simulator](https://github.com/glaux-eth/glaux/tree/main/docs/survival-simulator). | [`v0.11.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.11.0) uses the frozen `v0.6.0` core, live at the same 6 `CREATE2` addresses on `4/4` Tier 1 Sepolia testnets (Ethereum, Arbitrum, Base and OP).<br> [`device-probe`](https://github.com/glaux-eth/glaux/tree/main/docs/device-probe) checks WebAuthn and EIP-712. The [ERC-4337/ERC-6492 probe](https://github.com/glaux-eth/glaux/blob/main/scripts/testnet/probe_bundler_erc6492.py) tests bundlers and signatures with read-only calls. The [EIP-7708 Glamsterdam guard](https://github.com/glaux-eth/glaux/blob/main/sdk/src/preflightGuards.ts) excludes native ETH logs from token sweep checks. |
| [`glaux-eth/slh-dsa-verifier`](https://github.com/glaux-eth/slh-dsa-verifier) | Audit-ready core + experimental examples | Standalone Solidity verifier for Pure `SLH-DSA-SHA2-128s`. It uses only the SHA-256 precompile and no storage. See the [ERC-7913 adapter](https://github.com/glaux-eth/slh-dsa-verifier/blob/main/examples/Erc7913SlhVerifier.sol) and the [standalone npm package](https://github.com/glaux-eth/slh-dsa-verifier/tree/main/packages/npm). | [`v0.1.0`](https://github.com/glaux-eth/slh-dsa-verifier/tree/v0.1.0) has a `2,058 B` runtime. The [Audit Co-Funding brief](https://github.com/glaux-eth/slh-dsa-verifier/blob/main/docs/AUDIT_COFUNDING.md) covers the `127` SLOC core.<br>[SLH-DSA Capability Fragments](https://github.com/glaux-eth/slh-dsa-verifier/blob/main/docs/CAPABILITY_FRAGMENTS.md) demonstrate spending limits and duress signals with the unchanged verifier. Both Prague and Osaka passed `21/21` fragment tests. |
| [`glaux-eth/fips205-evm-bench`](https://github.com/glaux-eth/fips205-evm-bench) | Benchmark kit | Reproducible FIPS 205 conformance and gas benchmarks for `GlauxPure`, Circle Arc `ArcIPQ` and `Draft8538Raw`. The [EEST export guide](https://github.com/glaux-eth/fips205-evm-bench/blob/main/docs/eip8538-upstream-submission.md) shows how to generate and replay `46` curated EIP-8538 vectors. | The Python oracle and Solidity verifier agree across [`180` vector entries](https://github.com/glaux-eth/fips205-evm-bench/blob/main/reports/reproduction.md) (`173` distinct inputs). Prague and Osaka match on verdicts and gas, with a median of `831,665` gas for accepted signatures. |
| [`glaux-eth/pq-stark-prover`](https://github.com/glaux-eth/pq-stark-prover) | Experimental, unaudited | Zero-dependency Rust STARK prover and Solidity batch verifiers. [Zero-DKG STARK Quorum](https://github.com/glaux-eth/pq-stark-prover/tree/main/quorum) on `main` proves that independent SLH-DSA approvals meet a threshold by signer count or total weight. | [`v0.3.1`](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v0.3.1) documents the [Ethereum Mainnet batch](https://etherscan.io/tx/0x7cd002451fa8a1f11860d078981096d83e86a76acc7f07d5939ed9c300690a32) of `128` SLH-DSA signatures at `4.90M` gas (`38,277` gas/sig).<br>The transparent, unaudited quorum prototype uses a `100,177 B` test proof. Calculated transaction gas was `4.69M` on both Prague and Osaka. Gas breaks even at `t* = 5` signers versus raw SLH-DSA verification. |

## Testnet candidate deployments (`canonical: false`)

The 2026-12-17 **`v0.6.0`** broadcasts deployed all six frozen core `CREATE2` contracts (`F`, `V`, `C`, `R`, `I`, `Entry`) with identical addresses and verified runtime code hashes across **four Tier 1 Sepolia testnets** — **Ethereum Sepolia** (`11155111`), **Arbitrum Sepolia** (`421614`), **Base Sepolia** (`84532`), and **OP Sepolia** (`11155420`) — reusing the matching 2026-12-08 `F` and `V` verifiers on the first three networks. See the [live Tier 1 deployment records, transaction hashes, and verification commands](https://github.com/glaux-eth/glaux/blob/main/docs/multichain.md#live-tier-1-testnets-v060-pre-canonical-candidate-canonical-false) and [candidate manifest](https://github.com/glaux-eth/glaux/blob/main/deploy/glaux-k1-testnet-candidate.json) (`initHash(I) = 0xbd6395082d01ccc117201e039861fec195ca8abc740682d61df84285839a6ce6`; earlier 2026-12-14 `v0.4.0` bundler probes are recorded in [`docs/pq-aa-matrix.md`](https://github.com/glaux-eth/glaux/blob/main/docs/pq-aa-matrix.md)):

| Role | Contract | Address on all four Tier 1 Sepolia testnets |
| --- | --- | --- |
| `F` | `P256Verifier` | `0xA8Aa7d6525aB427D1A4a51cE2a4b2ad7D97d6EF3` |
| `V` | `GlauxSlhVerifier` | `0x8E54Ce06A80620061bf0c54251F5F888b800CAf9` |
| `C` | `GlauxChecks` | `0xD09dfd9DAEF8A1c6b89b54c759351913917D3a2d` |
| `R` | `GlauxCold` | `0x3b7A0Ba150d21F5081Ad382E325D26a9536882da` |
| `I` | `GlauxAccount` | `0x91cc8B13A3860F6b35DDb2E6860825E833b0dC06` |
| `Entry` (`E`) | `GlauxEntry` | `0x1338667649bBfb818ee6d9F938CF34C3f722b79f` |

All deployments are unaudited and for testing only (`canonical: false`). The candidate manifest covers only the six frozen core contracts; `codehash.lock` also pins the opt-in `src/modules/` and `src/upgrades/` contracts (unbroadcast).

## Background and contact

- Technical writeups: [A standalone SLH-DSA verifier and a dormant post-quantum reserve for Ethereum accounts](https://ethresear.ch/t/a-standalone-slh-dsa-verifier-and-a-dormant-post-quantum-reserve-for-ethereum-accounts/26347) and [Transparent hash-based STARK aggregation for post-quantum ERC-4337 smart accounts on today's EVM](https://ethresear.ch/t/transparent-hash-based-stark-aggregation-for-post-quantum-erc-4337-smart-accounts-on-todays-evm-zero-dependency-rust-prover-solidity-verifier/26431) (`ethresear.ch`)
- Community discussion: [Dormant SLH-DSA reserve, MIGRA, live 3-Sepolia candidate, and ERC-4337/ERC-7562 limits in glaux v0.4.0](https://ethereum-magicians.org/t/dormant-slh-dsa-reserve-migra-live-3-sepolia-candidate-and-erc-4337-erc-7562-limits-in-glaux-v0-4-0/30722) (Ethereum Magicians)
- Discussions: [glaux-eth Discussions](https://github.com/orgs/glaux-eth/discussions)
- Security disclosures: report privately via the repository's GitHub Security Advisories or email `glaux-eth@protonmail.com`

---

Created and maintained by Samuele Martinalli ([@bernalli](https://github.com/bernalli)).
