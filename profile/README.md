<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="260" />
  </picture>
</p>

# Recover the same Ethereum account across chains

**Glaux is a personal Ethereum smart account you can recover across chains without your old private keys or a vendor cosigner.**
Sign each key change once. On a compatible network where you’ve never used the account, replay the signed history and spend with your current keys at the same address.
Old keys remain valid on each network until it receives the change.

> **Unaudited. Do not use real funds.** The account deployments are testnet candidates. The Mainnet batch was a verification experiment. [Security policy](https://github.com/glaux-eth/.github/blob/main/SECURITY.md)

## Repositories

| Project | What it does | Evidence |
| --- | --- | --- |
| [Glaux](https://github.com/glaux-eth/glaux) [`v0.12.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.12.0) | Personal smart accounts and a [TypeScript SDK](https://github.com/glaux-eth/glaux/tree/v0.12.0/sdk) | Six core contracts at the same addresses on [4 Sepolia testnets](#testnet-deployments) |
| [slh-dsa-verifier](https://github.com/glaux-eth/slh-dsa-verifier) [`v0.1.0`](https://github.com/glaux-eth/slh-dsa-verifier/tree/v0.1.0) | Standalone Solidity verifier for Pure FIPS 205 `SLH-DSA-SHA2-128s` | [**2,058 B** runtime](https://github.com/glaux-eth/slh-dsa-verifier/blob/v0.1.0/AUDIT_SCOPE.md), zero storage slots, SHA-256 precompile only |
| [pq-stark-prover](https://github.com/glaux-eth/pq-stark-prover) [`v0.4.0`](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v0.4.0) | Rust STARK prover and Solidity batch verifier | [**38,277 gas/sig**](https://github.com/glaux-eth/pq-stark-prover/blob/v0.4.0/docs/evidence-v3.md#ethereum-mainnet-demonstration) for 128 SLH-DSA signatures in one Ethereum Mainnet transaction |
| [fips205-evm-bench](https://github.com/glaux-eth/fips205-evm-bench) | FIPS 205 conformance and EVM gas benchmarks | [Python and Solidity agree](https://github.com/glaux-eth/fips205-evm-bench/blob/main/reports/reproduction.md) on 180 vector entries covering 173 distinct inputs |

**[Zero-DKG STARK Quorum](https://github.com/glaux-eth/pq-stark-prover/tree/v0.4.0/quorum)** proves that independent SLH-DSA approvals meet a count or weight threshold without distributed key generation.
The model puts the transaction gas break-even against direct verification at **`t* = 5` signers** ([ethresear.ch #26464](https://ethresear.ch/t/zero-dkg-hash-only-post-quantum-threshold-quorums-on-todays-evm-4-69m-gas-t-5-break-even/26464)).
The proposed [`IQuorumVerifier`](https://github.com/glaux-eth/pq-stark-prover/blob/v0.4.0/quorum/examples/IQuorumVerifier.sol) has ERC-165 interface ID `0xcf61b5e4` ([Ethereum Magicians #30833](https://ethereum-magicians.org/t/proposal-for-a-threshold-quorum-verifier-interface-iquorumverifier/30833)).

[Recovery walkthrough](https://github.com/glaux-eth/glaux/blob/v0.12.0/docs/recovery-walkthrough.md) · [2-of-4 key loss simulator](https://github.com/glaux-eth/glaux/tree/v0.12.0/docs/survival-simulator) · [Device compatibility checks](https://github.com/glaux-eth/glaux/tree/v0.12.0/docs/device-probe)

## Who controls the account?

| [Account design](https://github.com/glaux-eth/glaux/blob/v0.12.0/docs/comparison.md) | Authorization | Glaux |
| --- | --- | --- |
| Single-owner passkey account | One passkey can authorize a transfer. | The classical core requires any 2 of 3 or 2 of 4 equal keys. |
| EIP-7702 delegated account | The original private key can replace the delegation. | The account has no underlying EOA master key. |
| Service-cosigned wallet | A provider participates in signing. | The holder can replace a lost classical key with two current classical keys. |
| Multisig with chain-specific rotations | Each network requires a separate set of signatures. | Sign once and deliver the changes in order on each network. |

**Keep signing keys independent.** If one unlocked phone or sync account controls two classical keys, it can spend through the core. In a 2-of-4 setup, two offline keys cover loss of the phone. They cannot stop someone who controls both daily keys.

**Daily spending limits are opt-in.** Experimental modules are off by default. Each policy applies only to calls routed through its module.
Before migration, `GlauxClassicalPolicyModule` supports rolling 24-hour caps, delays and a guardian freeze. Two current classical keys can still spend directly through the core during a freeze.
In post-quantum mode, `GlauxPqDailyModule` limits individual operations and caps tokens and fees per period.

**Post-quantum migration.** If configured, two current SLH-DSA reserve keys can permanently retire classical signing on each network where the migration lands.
They can also authorize a core replacement pinned to a specific code hash at the same address. One classical key and one reserve key cannot satisfy either threshold.

## Recovery on a new network

1. **Rebuild the history.** A compatible client can reconstruct published changes from the account address or creation record (`BirthSegment`) and historical logs and calldata. Keep the creation proofs and any unpublished signed changes. If a node has pruned the history, you’ll need another source or a saved copy.
2. **Replay the changes.** `GlauxEntry` can deploy the account and call `updateAndSpend` to apply the signed rotations and spend with the current keys. One transaction can handle up to 255 classical updates if they fit the network’s gas limit. Split longer histories across transactions.

## What the STARK results measure

- **[Mainnet transaction and verification steps](https://github.com/glaux-eth/pq-stark-prover/blob/v0.4.0/README.md#verify-mainnet-in-10-seconds).** One key signed 128 distinct synthetic operation hashes. The transaction used 4,899,342 gas including calldata. Dividing by 128 and rounding up gives the per-signature figure above. This figure excludes off-chain proving costs. The classical soundness bound for the [`v0.3.1` core](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v0.3.1) gives no end-to-end quantum security guarantee.
- **Quorum model.** The estimated transaction cost for two approvals is 4,692,557 gas. The five-signer comparison uses a worst case of 4,725,381 gas for a proof with room for 16 approvals. Calldata breaks even at 13 signers. The coordinator sees who signed, and the prototype’s administrator can change the roster and threshold without a quorum proof.

## Testnet deployments

The [Glaux candidate manifest](https://github.com/glaux-eth/glaux/blob/v0.12.0/deploy/glaux-k1-testnet-candidate.json) marks these deployments `canonical: false`.
The six contracts frozen at `v0.6.0` passed [deployment, P-256 precompile and runtime code hash checks](https://github.com/glaux-eth/glaux/blob/v0.12.0/docs/multichain.md) on Ethereum Sepolia (`11155111`), Arbitrum Sepolia (`421614`), Base Sepolia (`84532`) and OP Sepolia (`11155420`).
Full release qualification remains open, including [recovery](https://github.com/glaux-eth/glaux/blob/v0.12.0/docs/recovery-proof-runbook.md), delivery, bundler and physical device tests.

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
