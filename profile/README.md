<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="260" />
  </picture>
</p>

<h3 align="center">Delegate convenience. Depend on no one.</h3>

**[Glaux](https://github.com/glaux-eth/glaux)** is a sovereign, self-custodial personal smart account for Ethereum. Designed for everyday smartphone use, it gives the account holder control through a 2-of-3 or 2-of-4 on-chain quorum with any mix of phone keys, passkeys, security keys and hardware wallets. Holders can replace lost keys and keep the same address. Native-gas transactions work independently of wallet providers and bundlers, and hybrid accounts can bind a post-quantum reserve at creation.

- **[Multi-testnet account recovery](#testnet-deployments).** Live recovery and atomic catch-up passed on Ethereum Sepolia and a fresh Arbitrum Sepolia account with `0 B` of private backup for published updates.
- **[Standalone FIPS 205 Solidity verifier](#repositories).** `GlauxSlhVerifier` verifies `SLH-DSA-SHA2-128s` in **2,058 B** runtime bytecode (120 SLOC contract + 7 SLOC interface, 127 SLOC total; 0 storage slots, SHA-256 precompile only).
- **[Ethereum Mainnet STARK proof](#what-the-stark-results-measure).** One Mainnet transaction verified **128 FIPS 205 signatures at `38,277 gas/sig`** including calldata, using a hash-only STARK with zero `crates.io` dependencies.

[Recovery walkthrough](https://github.com/glaux-eth/glaux/blob/v0.15.0/docs/recovery-walkthrough.md) · [2-of-4 key loss simulator](https://github.com/glaux-eth/glaux/tree/v0.15.0/docs/survival-simulator) · [Device compatibility checks](https://github.com/glaux-eth/glaux/tree/v0.15.0/docs/device-probe)

## Repositories

| Project | What it does | Evidence |
| --- | --- | --- |
| [Glaux](https://github.com/glaux-eth/glaux) [`v0.15.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.15.0) | Self-custodial personal smart account and [TypeScript SDK](https://github.com/glaux-eth/glaux/tree/v0.15.0/sdk) | Local k2 reference candidate and six frozen `v0.6.0` k1 contracts live on [4 Sepolia testnets](#testnet-deployments) |
| [slh-dsa-verifier](https://github.com/glaux-eth/slh-dsa-verifier) [`v0.2.0`](https://github.com/glaux-eth/slh-dsa-verifier/releases/tag/v0.2.0) | Standalone Pure FIPS 205 Solidity verifier for `SLH-DSA-SHA2-128s` and optional ERC-7913 adapter | [**2,058 B** runtime, 127 SLOC total](https://github.com/glaux-eth/slh-dsa-verifier/blob/v0.2.0/AUDIT_SCOPE.md) (120 SLOC verifier contract + 7 SLOC interface; frozen `GlauxSlhVerifier.sol` unchanged from `v0.1.0`), 0 storage slots, SHA-256 precompile only |
| [leansphincs-verifier](https://github.com/glaux-eth/leansphincs-verifier) [`v0.1.0`](https://github.com/glaux-eth/leansphincs-verifier/releases/tag/v0.1.0) | Standalone Solidity and Yul verifier for `leanSPHINCS-160`, a stateless hash-based scheme using only Keccak-256 | [**5,692 B** runtime, ~93.1k gas](https://github.com/glaux-eth/leansphincs-verifier/releases/tag/v0.1.0), 0 storage slots, identical Prague and Osaka bytecode |
| [pq-stark-prover](https://github.com/glaux-eth/pq-stark-prover) [`v2.0.0`](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v2.0.0) | Rust STARK prover and Solidity verifiers for five active post-quantum signature families, with zero `crates.io` dependencies | [**38,277 gas/sig**](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/docs/evidence-v3.md#ethereum-mainnet-demonstration) for 128 SLH-DSA signatures in one Ethereum Mainnet transaction |
| [fips205-evm-bench](https://github.com/glaux-eth/fips205-evm-bench) | FIPS 205 conformance and EVM gas benchmarks | [Python and Solidity agree](https://github.com/glaux-eth/fips205-evm-bench/blob/main/reports/reproduction.md) on 180 vector entries covering 173 distinct inputs |

**npm** · [`@glaux-eth/sdk@0.12.0`](https://www.npmjs.com/package/@glaux-eth/sdk/v/0.12.0) (latest) · [`@glaux-eth/slh-dsa-verifier@0.2.0`](https://www.npmjs.com/package/@glaux-eth/slh-dsa-verifier/v/0.2.0) (latest)

`@glaux-eth/sdk@0.15.0` is prepared in the repository checkout. npm still serves `0.12.0` as `latest`.

**[Zero-DKG STARK Quorum](https://github.com/glaux-eth/pq-stark-prover/tree/v2.0.0/quorum)** proves that approvals meet a count or voting weight threshold. Each signer generates an independent key. One proof covers up to 128 signers.
At capacity 16, the [cubic blinded gas model](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/quorum/docs/security-council-profiles.md#modeled-transactions) breaks even with direct SLH-DSA verification at **5 signers** (`t* = 5`).
The [`IQuorumVerifier`](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/quorum/examples/IQuorumVerifier.sol) interface is part of [draft ERC-8569](https://github.com/ethereum/ERCs/pull/2400).

## New in Glaux `v0.15.0`

Glaux `v0.15.0` includes the local, undeployed [k2 core candidate](https://github.com/glaux-eth/glaux/blob/v0.15.0/deploy/glaux-k2-testnet-candidate.json) (`canonical: false`). `GlauxSlhVerifier.sol` is unchanged at `2,058 B` of runtime bytecode.

- **[Offline recovery web app](https://github.com/glaux-eth/glaux/tree/v0.15.0/apps/recovery-web).** Adds two-key signing for key replacement and spending, JSON or QR handoff to a second device, dual-RPC freshness checks and offline `GLXC` recovery capsule verification. Deployment checks and transaction planning stay pinned to the live k1 runtimes.
- **SDK policy and recovery.** [`policy.ts`](https://github.com/glaux-eth/glaux/blob/v0.15.0/sdk/src/policy.ts) adds five helpers for migrated accounts, covering activation and ERC-7579 policy and namespace encoding. SDK recovery hardening covers capsule validation, passphrase handling and file-backed storage.
- **Code hash lock.** [`codehash.lock`](https://github.com/glaux-eth/glaux/blob/v0.15.0/codehash.lock) pins `50` entries, including the opt-in `GlauxCoa7579Validator` with its per-operation fee cap. All entries are marked `canonical: false`.

Earlier Glaux releases added the [`coa-lint` migration policy linter](https://github.com/glaux-eth/glaux/blob/v0.15.0/sdk/src/coaLint.ts), the opt-in [`GlauxStagioniEscrow` inheritance module](https://github.com/glaux-eth/glaux/blob/v0.15.0/src/modules/GlauxStagioniEscrow.sol), experimental [capability fragments](https://github.com/glaux-eth/glaux/blob/v0.15.0/src/modules/GlauxCapabilityFragmentAccount.sol) with a stateless `leanSPHINCS-160` fallback, the `Glaux7579Adapter` namespace-aware guard for post-quantum accounts, and `Glaux8151VouchModule` for relayable EIP-8151 vouches.

## New in `pq-stark-prover` `v2.0.0`

- **[Five active signature families](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/README.md#five-scheme-comparison-v200).** Direct Solidity and recursive STARK L2 verifiers cover `SLH-DSA-SHA2-128s`, `leanSPHINCS-160`, `Falcon-512`, `ML-DSA-65` and stateful `leanXMSS`, with draft ERC-8569 adapters for each. The release retires Calendar-SHRINCS and reserves scheme ID `0x05`.
- **[Standalone EIP-8288 draft adapter](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/README.md#eip-8288-draft-adapter).** Supports `no_std` builds and covers four pinned draft profiles with `211` offline vectors.
- **[Offline Ethereum PQ benchmark](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/README.md#offline-ethereum-pq-benchmark).** Replays `23` rows across three columns covering prover results, raw EVM verifiers and draft protocol models. Calldata-bearing rows use both `40` and `64 gas/B` floors.
- **[Prover throughput speedups](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/README.md#prover-throughput-improvements-and-hardware-expectations).** Parallel FFTs, Merkle reduction and query evaluation preserve the proof format. Eligible Merkle trees cache 16-leaf group roots, and ML-DSA-65 reuses L1a preprocessing.

## Who controls the account?

Glaux is designed primarily for everyday smartphone use while staying open to any mix of keys: device-bound phone keys, passkeys, FIDO2 security keys and hardware wallets. Each key gets one vote.

| [Account design](https://github.com/glaux-eth/glaux/blob/v0.15.0/docs/comparison.md) | Authorization | Glaux |
| --- | --- | --- |
| Single-owner passkey account | One passkey can authorize a transfer. | The classical core requires any 2 of 3 or 2 of 4 equal keys. |
| EIP-7702 delegated account | The original private key can replace the delegation. | The account has no underlying EOA master key. |
| Service-cosigned wallet | A provider participates in signing. | The holder can replace a lost classical key with two current classical keys. |
| Multisig with chain-specific rotations | Each network requires a separate set of signatures. | Sign once and deliver the changes in order on each network. |

**Keep signing keys independent.** In a 2-of-4 setup, two offline keys cover loss of the phone. An unlocked phone or sync account with access to two classical keys can authorize spending.

### Module controls

Experimental ERC-7579 modules are off by default. On every module call, Glaux checks the code hash and guards all 8 core storage slots.
The live k1 core blocks EIP-7702 delegation targets with the `0xef0100` prefix. The k2 candidate blocks the full `0xef01` prefix. You can disconnect a module in `O(1)` without calling its `onUninstall` code.

**Daily spending limits are opt-in.** Each policy applies only to calls routed through its module.
Before migration, `GlauxClassicalPolicyModule` supports rolling 24-hour caps, delays and a guardian freeze. Two current classical keys can still spend directly through the core during a freeze.
In post-quantum mode, `GlauxPqDailyModule` limits individual operations and caps tokens and fees per period.

### Post-quantum keys

In hybrid mode, bind at least two FIPS 205 `SLH-DSA` keys to your address at creation. Classical keys can never change or remove that reserve.
Daily spending uses classical signatures. You pay no gas for post-quantum verification on those payments.
SLH-DSA is stateless. Losing track of past signatures can’t lock you out.

Two reserve keys can permanently retire classical signing. Make the switch on each chain while your classical keys are still safe.
You can also start **100% PQ-only** (`n = 0`) from block 0.
Only your post-quantum keys can approve a core upgrade. Two must sign the exact code hash. A classical key can’t supply either vote.

## Recovery on a new network

With your current keys and public chain data, you need **`0 B` of private backup** for published changes. Submit recovery on a new network through `GlauxEntry` as a standard native-gas Ethereum transaction.
Old keys remain valid on each network until it receives the change.

1. **Rebuild the history.** Start with your address or creation record (`BirthSegment`). A compatible client can rebuild published changes from public logs and transaction data. Keep the creation proofs and any unpublished signed changes. If a node has dropped the history, use another source or a saved copy.
2. **Replay the changes.** `GlauxEntry` can deploy the account and call `updateAndSpend`. This applies the signed changes in order and lets you spend with your current keys. One transaction can handle up to 255 classical updates if they fit the network’s gas limit. Split longer histories across transactions.

## What the STARK results measure

The Mainnet batch and blinded quorum use hash-only STARK proofs without pairings or a trusted setup. The [`pq-stark-prover` README](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/README.md#zero-dkg-stark-quorum) has the gas tables and reproduction steps.

- **[Mainnet batch proof](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/README.md#verify-mainnet).** One key signed 128 distinct synthetic operation hashes. The transaction used `4,899,342` gas including calldata. The frozen [`v0.3.1` core](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v0.3.1) documents the classical proof soundness bound.
- **Blinded quorum (historical cubic baseline).** At capacity 16, the 2-approval fixture models `4,915,856` worst-case tx gas (`29.3%` of the EIP-7825 cap). Compared with direct `SLH-DSA-SHA2-128s` verification, the cubic model breaks even at **5 signers** for gas (`t* = 5`) and **14 signers** for calldata. For `9-of-12`, raw verification costs **1.8031×** in the 2-approval model extrapolation and **1.65×** against the [local 9-approval Safe 1.5.0 benchmark](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/quorum/examples/safe-9of12/README.md#measured-safe-150-transaction) (`5,364,514` worst-case gas).
- **[Compact Fp4 verification](https://github.com/glaux-eth/pq-stark-prover/blob/v2.0.0/quorum/examples/fp4-erc8569/README.md#measured-gas-and-wire-sizes).** Live Sepolia transactions for `Fp4Compact128 V2` at `C64` and `C128` were under `128 KiB` signed. The `v1.2.0` fixtures fit Osaka’s transaction gas cap for standalone ERC-1271 calls. Safe 1.5.0 `execTransaction` requires a gas limit above that cap because of nested EIP-150 forwarding.

The quorum controller requires a STARK proof for roster and policy changes. The coordinator sees who signed. A policy with only one qualifying signer set, such as unanimity, reveals that set to public observers.

## Testnet deployments

The frozen `v0.6.0` k1 core remains live on four Sepolia testnets (`canonical: false`). The [k1 deployment manifest](https://github.com/glaux-eth/glaux/blob/v0.15.0/deploy/glaux-k1-testnet-candidate.json) records the six contracts and their shared addresses.
The six contracts passed [deployment, P-256 precompile and runtime code hash checks](https://github.com/glaux-eth/glaux/blob/v0.15.0/docs/multichain.md) on Ethereum Sepolia (`11155111`), Arbitrum Sepolia (`421614`), Base Sepolia (`84532`) and OP Sepolia (`11155420`).
Live recovery and atomic catch-up passed on Ethereum Sepolia and a fresh Arbitrum Sepolia account ([recovery proof bundle](https://github.com/glaux-eth/glaux/tree/main/docs/proofs/issue-46), [runbook](https://github.com/glaux-eth/glaux/blob/main/docs/recovery-proof-runbook.md)).

**[Keyless `v0.6.0` probes](https://github.com/glaux-eth/glaux/tree/main/docs/proofs/issue-47)**

- **ERC-4337 bundler estimates** met the `500,000` verification gas limit only on Arbitrum Sepolia, Base Sepolia and OP Sepolia. On [Ethereum Sepolia](https://github.com/glaux-eth/glaux/blob/main/docs/proofs/issue-47/live-v060-11155111.json), Candide returned `AA13` and Pimlico estimated `714,172` verification gas.
- **Deployless ERC-6492 verification** passed on all four Sepolia networks.

Full release qualification remains open for per-network cost comparisons, live `eth_sendUserOperation` broadcasts, and physical device tests.

| Role | Contract | Shared `CREATE2` address |
| --- | --- | --- |
| `F` | `P256Verifier` | `0xA8Aa7d6525aB427D1A4a51cE2a4b2ad7D97d6EF3` |
| `V` | `GlauxSlhVerifier` | `0x8E54Ce06A80620061bf0c54251F5F888b800CAf9` |
| `C` | `GlauxChecks` | `0xD09dfd9DAEF8A1c6b89b54c759351913917D3a2d` |
| `R` | `GlauxCold` | `0x3b7A0Ba150d21F5081Ad382E325D26a9536882da` |
| `I` | `GlauxAccount` | `0x91cc8B13A3860F6b35DDb2E6860825E833b0dC06` |
| `Entry` (`E`) | `GlauxEntry` | `0x1338667649bBfb818ee6d9F938CF34C3f722b79f` |

## Status and security

Glaux account deployments are for testnet use with test funds, and independent security audits are pending.

[Security policy](https://github.com/glaux-eth/.github/blob/main/SECURITY.md)

## Contact

For general questions, use [Glaux Discussions](https://github.com/orgs/glaux-eth/discussions). Report security issues privately to `glaux-eth@protonmail.com`.

---

Created and maintained by Samuele Martinalli ([@bernalli](https://github.com/bernalli)).
