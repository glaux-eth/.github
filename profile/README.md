<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="260" />
  </picture>
</p>

<h3 align="center">Delegate convenience. Depend on no one.</h3>

**glaux-eth** builds open-source infrastructure for sovereign self-custody and hash-based cryptography on Ethereum. Its projects help people keep control of their accounts after losing a device or vendor, and give developers practical ways to verify post-quantum signatures within Ethereum’s transaction limits.

> **Unaudited · testnets only · do not use real funds.** [Security policy](https://github.com/glaux-eth/.github/blob/main/SECURITY.md)

## Three Pillars

### 1. Sovereign Self-Custody ([`glaux`](https://github.com/glaux-eth/glaux))

A stolen seed phrase cannot be revoked, and users of vendor-managed wallets can lose access when an app, cloud service, or bundler disappears. Glaux distributes control across a `2-of-3` or `2-of-4` quorum of independent keys. The holder can replace a lost key with one signed update replayed on compatible networks at the same address. Published updates need `0 B` of private backup to reconstruct, and recovery uses ordinary Ethereum transactions. An `SLH-DSA` reserve set at account creation can retire classical signing or replace the account core without a hard fork. Accounts can also start in reserve-only mode.

[Recovery walkthrough](https://github.com/glaux-eth/glaux/blob/v0.14.0/docs/recovery-walkthrough.md) · [2-of-4 key loss simulator](https://github.com/glaux-eth/glaux/tree/v0.14.0/docs/survival-simulator) · [Device compatibility checks](https://github.com/glaux-eth/glaux/tree/v0.14.0/docs/device-probe)

### 2. Hash-Based Proving & Threshold Quorums ([`pq-stark-prover`](https://github.com/glaux-eth/pq-stark-prover))

Sending raw `SLH-DSA-SHA2-128s` signatures in one transaction exceeds Geth’s `128 KiB` transaction-pool limit at 17 signatures. Modeled direct verification exceeds Osaka’s transaction gas cap at 18. One Mainnet demonstration verified **128 FIPS 205 signatures at `38,277 gas/sig`** using a single hash-only STARK. The raw verification model uses about 25.7 times as much gas per signature. The prover also supports count and weighted thresholds across independent signers without a trusted setup or distributed key generation. Its quorum suites cover six signature families through [`IQuorumVerifier`](https://github.com/glaux-eth/pq-stark-prover/blob/v1.2.0/quorum/examples/IQuorumVerifier.sol) (`0xcf61b5e4`), the interface proposed in draft [ERC-8569](https://ethereum-magicians.org/t/erc-8569-threshold-quorum-verifiers/30833).

### 3. Standalone Verifiers & Conformance ([`slh-dsa-verifier`](https://github.com/glaux-eth/slh-dsa-verifier) · [`leansphincs-verifier`](https://github.com/glaux-eth/leansphincs-verifier) · [`fips205-evm-bench`](https://github.com/glaux-eth/fips205-evm-bench))

Protocol developers need compact verifiers they can integrate independently, with reproducible results and measurable gas costs. The FIPS 205 verifier fits in **2,058 B runtime** and the `leanSPHINCS-160` verifier fits in **5,692 B runtime**. Each uses zero storage slots and produces the same bytecode on Prague and Osaka. The conformance suite cross-checks Solidity against an independent Python implementation and measures worst-case gas for rejecting invalid signatures, giving protocol developers evidence for integration and precompile pricing.

## Repositories

| Repository | Release | Role | Verified evidence |
| --- | --- | --- | --- |
| [`glaux`](https://github.com/glaux-eth/glaux) | [`v0.14.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.14.0) | Personal smart accounts, offline recovery tooling, and [TypeScript SDK](https://github.com/glaux-eth/glaux/tree/v0.14.0/sdk) | Six core contracts byte-identical from `v0.6.0` on [four Sepolia testnets](#testnet-deployments) · live multi-testnet recovery (#46) |
| [`pq-stark-prover`](https://github.com/glaux-eth/pq-stark-prover) | [`v1.2.0`](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v1.2.0) | Hash-only recursive STARK prover for signature batches and threshold quorums | [**38,277 gas/sig**](https://github.com/glaux-eth/pq-stark-prover/blob/v1.2.0/docs/evidence-v3.md#ethereum-mainnet-demonstration) for 128 FIPS 205 signatures in one Mainnet transaction · 48 of 48 direct-verification transactions confirmed across four testnets |
| [`slh-dsa-verifier`](https://github.com/glaux-eth/slh-dsa-verifier) | [`v0.2.0`](https://github.com/glaux-eth/slh-dsa-verifier/releases/tag/v0.2.0) | Standalone Pure FIPS 205 `SLH-DSA-SHA2-128s` Solidity verifier and optional ERC-7913 adapter | [**2,058 B runtime**, 127 SLOC](https://github.com/glaux-eth/slh-dsa-verifier/blob/v0.2.0/AUDIT_SCOPE.md) (frozen `GlauxSlhVerifier.sol` unchanged from `v0.1.0`), 0 storage slots |
| [`leansphincs-verifier`](https://github.com/glaux-eth/leansphincs-verifier) | [`v0.1.0`](https://github.com/glaux-eth/leansphincs-verifier/releases/tag/v0.1.0) | Standalone Solidity/Yul verifier for `leanSPHINCS-160` (stateless hash-based, Keccak-256 only; not FIPS 205) | [**5,692 B runtime**, ~93.1k execution gas](https://github.com/glaux-eth/leansphincs-verifier/releases/tag/v0.1.0) |
| [`fips205-evm-bench`](https://github.com/glaux-eth/fips205-evm-bench) | — | FIPS 205 conformance corpus, EEST/EIP-8538 vectors, and EVM gas benchmarks | [Python and Solidity agree](https://github.com/glaux-eth/fips205-evm-bench/blob/main/reports/reproduction.md) on 180 vector entries (173 distinct inputs) |

**npm** · [`@glaux-eth/sdk@0.12.0`](https://www.npmjs.com/package/@glaux-eth/sdk/v/0.12.0) (latest) · [`@glaux-eth/slh-dsa-verifier@0.2.0`](https://www.npmjs.com/package/@glaux-eth/slh-dsa-verifier/v/0.2.0) (latest)

`@glaux-eth/sdk@0.14.0` is prepared in the repository but not yet published on npm.

## Verified Public Evidence & Boundaries

- **Ethereum Mainnet STARK batch ([`v0.3.1` core](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v0.3.1)).** One Mainnet transaction verified 128 `SLH-DSA-SHA2-128s` signatures over distinct synthetic operation hashes under one key (`4,899,342` total gas, `38,277 gas/sig`, excluding off-chain proving). Classical Johnson soundness bounds give no end-to-end quantum security guarantee. [Verification commands](https://github.com/glaux-eth/pq-stark-prover/blob/v1.2.0/README.md#verify-mainnet)
- **Blinded Zero-DKG quorum (`v1.2.0`, cubic baseline).** At capacity 16 with two approvals (`4,915,856` worst-case tx gas, `29.3%` of the EIP-7825 cap), the cubic blinded gas model beats direct `SLH-DSA-SHA2-128s` from **5 signers (`t* = 5`)** for gas and **14 signers** for calldata. For `9-of-12`, raw verification costs **1.8031×** in the 2-approval model extrapolation and **1.65×** against the [local 9-approval Safe 1.5.0 benchmark](https://github.com/glaux-eth/pq-stark-prover/blob/main/quorum/examples/safe-9of12/README.md#measured-safe-150-transaction) (`5,364,514` worst-case gas). Roster changes require a quorum proof, with no administrator override. The coordinator still sees who signed, and unanimity or dominant weights yield zero signer-subset anonymity. [Full quorum tables](https://github.com/glaux-eth/pq-stark-prover/blob/v1.2.0/README.md#zero-dkg-stark-quorum)
- **Live multi-testnet recovery (#46).** Recovery and atomic catch-up passed on Ethereum Sepolia and a fresh Arbitrum Sepolia account with `0 B` of private backup for published updates. [Issue #46 proof bundle](https://github.com/glaux-eth/glaux/tree/main/docs/proofs/issue-46) · [Reproduction steps](https://github.com/glaux-eth/glaux/blob/main/docs/recovery-proof-runbook.md)
- **Keyless `v0.6.0` probes (#47).** Deployless ERC-6492 verification passed on all four Sepolia networks. ERC-4337 bundler estimates met the `500,000` verification gas limit only on Arbitrum Sepolia, Base Sepolia and OP Sepolia. On [Ethereum Sepolia](https://github.com/glaux-eth/glaux/blob/main/docs/proofs/issue-47/live-v060-11155111.json), Candide returned `AA13` and Pimlico estimated `714,172` verification gas. Live `eth_sendUserOperation` broadcasts and physical device testing remain open. [Issue #47 proof bundle](https://github.com/glaux-eth/glaux/tree/main/docs/proofs/issue-47)

## Testnet Deployments

The six core contracts frozen at `v0.6.0` share identical `CREATE2` addresses on Ethereum Sepolia (`11155111`), Arbitrum Sepolia (`421614`), Base Sepolia (`84532`), and OP Sepolia (`11155420`). The [candidate manifest](https://github.com/glaux-eth/glaux/blob/v0.14.0/deploy/glaux-k1-testnet-candidate.json) marks them `canonical: false`. [Verification commands](https://github.com/glaux-eth/glaux/blob/v0.14.0/docs/multichain.md)

| Role | Contract | Shared `CREATE2` address |
| --- | --- | --- |
| `F` | `P256Verifier` | `0xA8Aa7d6525aB427D1A4a51cE2a4b2ad7D97d6EF3` |
| `V` | `GlauxSlhVerifier` | `0x8E54Ce06A80620061bf0c54251F5F888b800CAf9` |
| `C` | `GlauxChecks` | `0xD09dfd9DAEF8A1c6b89b54c759351913917D3a2d` |
| `R` | `GlauxCold` | `0x3b7A0Ba150d21F5081Ad382E325D26a9536882da` |
| `I` | `GlauxAccount` | `0x91cc8B13A3860F6b35DDb2E6860825E833b0dC06` |
| `Entry` (`E`) | `GlauxEntry` | `0x1338667649bBfb818ee6d9F938CF34C3f722b79f` |

## Contact

For general questions, use [Glaux Discussions](https://github.com/orgs/glaux-eth/discussions). Report security issues privately to `glaux-eth@protonmail.com`.

---

Created and maintained by Samuele Martinalli ([@bernalli](https://github.com/bernalli)).
