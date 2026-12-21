<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="260" />
  </picture>
</p>

<h3 align="center">Delegate convenience. Depend on no one.</h3>

**Glaux is a personal Ethereum smart account built to outlast the wallet apps, cloud passkeys, vendors, bundlers, and opt-in ERC-7579 modules you use—with a surviving key quorum, native-gas transactions, and a pre-provisioned post-quantum reserve at the same address, on today’s EVM.**

- **[No seed phrase, no single key, no MPC, no admin](#who-controls-the-account).** The EVM verifies any 2 of 3 or 4 equal keys on-chain.
- **[Recover in one transaction](#recovery-on-a-new-network).** Sign changes once. Replay public history and spend on any compatible chain, even a new L2.
- **[Stateless post-quantum reserve](#post-quantum-keys).** Build it into your address at no extra daily gas cost, or start fully post-quantum.
- **[Firewalled modules](#module-controls).** Off by default, checked on every call and removable even when broken.
- **[Open-source post-quantum stack](#repositories).** One Ethereum Mainnet transaction verified **128 FIPS 205 signatures at `38,277 gas/sig`**.

> **Unaudited · testnets only · do not use real funds.** [Security policy](https://github.com/glaux-eth/.github/blob/main/SECURITY.md)

## Repositories

| Project | What it does | Evidence |
| --- | --- | --- |
| [Glaux](https://github.com/glaux-eth/glaux) [`v0.12.0`](https://github.com/glaux-eth/glaux/releases/tag/v0.12.0) | Personal smart accounts and a [TypeScript SDK](https://github.com/glaux-eth/glaux/tree/v0.12.0/sdk) | Six core contracts at the same addresses on [4 Sepolia testnets](#testnet-deployments) |
| [slh-dsa-verifier](https://github.com/glaux-eth/slh-dsa-verifier) [`v0.1.0`](https://github.com/glaux-eth/slh-dsa-verifier/tree/v0.1.0) | Standalone Pure FIPS 205 Solidity verifier for `SLH-DSA-SHA2-128s` | [**2,058 B** runtime, 127 SLOC](https://github.com/glaux-eth/slh-dsa-verifier/blob/v0.1.0/AUDIT_SCOPE.md), 0 storage slots, SHA-256 precompile only |
| [pq-stark-prover](https://github.com/glaux-eth/pq-stark-prover) [`v0.5.1`](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v0.5.1) | Rust STARK prover and Solidity batch verifier | [**38,277 gas/sig**](https://github.com/glaux-eth/pq-stark-prover/blob/v0.5.1/docs/evidence-v3.md#ethereum-mainnet-demonstration) for 128 SLH-DSA signatures in one Ethereum Mainnet transaction |
| [fips205-evm-bench](https://github.com/glaux-eth/fips205-evm-bench) | FIPS 205 conformance and EVM gas benchmarks | [Python and Solidity agree](https://github.com/glaux-eth/fips205-evm-bench/blob/main/reports/reproduction.md) on 180 vector entries covering 173 distinct inputs |

**npm** · [`@glaux-eth/sdk@0.12.0`](https://www.npmjs.com/package/@glaux-eth/sdk/v/0.12.0) (alpha) · [`@glaux-eth/slh-dsa-verifier@0.1.0`](https://www.npmjs.com/package/@glaux-eth/slh-dsa-verifier/v/0.1.0) (latest)

**[Zero-DKG STARK Quorum](https://github.com/glaux-eth/pq-stark-prover/tree/v0.5.1/quorum)** proves that enough people approved an action by count or voting weight. Each signer creates their own key. One proof covers up to 128 signers.
At the capacity-16 fixture size, the [`v0.5.1` gas model](https://github.com/glaux-eth/pq-stark-prover/blob/v0.5.1/quorum/docs/security-council-profiles.md#modeled-transactions) favors the blinded proof over direct SLH-DSA verification from **5 signers** (`t* = 5`).
The proposed [`IQuorumVerifier`](https://github.com/glaux-eth/pq-stark-prover/blob/v0.5.1/quorum/examples/IQuorumVerifier.sol) has ERC-165 interface ID `0xcf61b5e4` ([ERC-8569 · Ethereum Magicians #30833](https://ethereum-magicians.org/t/erc-8569-threshold-quorum-verifiers/30833)).

[Recovery walkthrough](https://github.com/glaux-eth/glaux/blob/v0.12.0/docs/recovery-walkthrough.md) · [2-of-4 key loss simulator](https://github.com/glaux-eth/glaux/tree/v0.12.0/docs/survival-simulator) · [Device compatibility checks](https://github.com/glaux-eth/glaux/tree/v0.12.0/docs/device-probe)

## Who controls the account?

Mix keys from your phone’s secure element, passkeys, compatible YubiKeys and hardware wallets. Each key gets one vote.

| [Account design](https://github.com/glaux-eth/glaux/blob/v0.12.0/docs/comparison.md) | Authorization | Glaux |
| --- | --- | --- |
| Single-owner passkey account | One passkey can authorize a transfer. | The classical core requires any 2 of 3 or 2 of 4 equal keys. |
| EIP-7702 delegated account | The original private key can replace the delegation. | The account has no underlying EOA master key. |
| Service-cosigned wallet | A provider participates in signing. | The holder can replace a lost classical key with two current classical keys. |
| Multisig with chain-specific rotations | Each network requires a separate set of signatures. | Sign once and deliver the changes in order on each network. |

**Keep signing keys independent.** If one unlocked phone or sync account controls two classical keys, it can spend through the core. In a 2-of-4 setup, two offline keys cover loss of the phone. They cannot stop someone who controls both daily keys.

### Module controls

Experimental ERC-7579 modules are off by default. On every module call, Glaux checks the code hash and guards all 8 core storage slots.
It blocks EIP-7702 delegation targets (`0xef0100`). You can disconnect a module in `O(1)` without calling its `onUninstall` code.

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

With your current keys and public chain data, you need **`0 B` of private backup** for published changes. Recovery on a new network runs through `GlauxEntry` as a standard native-gas Ethereum transaction—no vendor server, no ERC-4337 bundler, and no seven-day wait.
Old keys remain valid on each network until it receives the change.

1. **Rebuild the history.** Start with your address or creation record (`BirthSegment`). A compatible client can rebuild published changes from public logs and transaction data. Keep the creation proofs and any unpublished signed changes. If a node has dropped the history, use another source or a saved copy.
2. **Replay the changes.** `GlauxEntry` can deploy the account and call `updateAndSpend`. This applies the signed changes in order and lets you spend with your current keys. One transaction can handle up to 255 classical updates if they fit the network’s gas limit. Split longer histories across transactions.

## What the STARK results measure

The batch verifier uses a hash-only STARK with no pairings or trusted setup. The Rust workspace has zero `crates.io` dependencies.

- **[Mainnet transaction and verification steps](https://github.com/glaux-eth/pq-stark-prover/blob/v0.5.1/README.md#verify-mainnet).** One key signed 128 distinct synthetic operation hashes. The transaction used 4,899,342 gas including calldata. Dividing by 128 and rounding up gives the per-signature figure above. This figure excludes off-chain proving costs. The classical soundness bound for the [`v0.3.1` core](https://github.com/glaux-eth/pq-stark-prover/releases/tag/v0.3.1) gives no end-to-end quantum security guarantee.
- **Blinded quorum (`v0.5.1`).** For two approvals at capacity 16, the wire proof is `103,993 B` and the estimated signed transaction is `104,504 B`. Proof verification costs `3,110,749` gas, down `574,420` gas (`15.59%`). The full `execute()` call uses `3,224,648` gas including verification.
- **Transaction costs.** The estimated fixture total is `4,900,324` gas. Pricing all calldata as nonzero with no refund gives a worst case of `4,915,856` gas (`29.3%` of the EIP-7825 cap of `16,777,216` gas). Holding proof size fixed, the model breaks even against direct `SLH-DSA-SHA2-128s` verification at **5 signers** for gas and **14 signers** for calldata. For a 9-of-12 council, direct verification costs **1.8031×** as much gas.

Roster and policy changes require STARK-proven `ROTATE_TAG` quorum proofs. No administrator can make them alone. `glaux.quorum.stark.zk.v1` is an unaudited research candidate for public signer-subset anonymity. The coordinator still sees who signed.

## Testnet deployments

The [Glaux candidate manifest](https://github.com/glaux-eth/glaux/blob/v0.12.0/deploy/glaux-k1-testnet-candidate.json) marks these deployments `canonical: false`.
The six contracts frozen at `v0.6.0` passed [deployment, P-256 precompile and runtime code hash checks](https://github.com/glaux-eth/glaux/blob/v0.12.0/docs/multichain.md) on Ethereum Sepolia (`11155111`), Arbitrum Sepolia (`421614`), Base Sepolia (`84532`) and OP Sepolia (`11155420`).
Live recovery and atomic catch-up passed on Ethereum Sepolia and a fresh Arbitrum Sepolia account ([Issue #46 proof bundle](https://github.com/glaux-eth/glaux/tree/main/docs/proofs/issue-46), [runbook](https://github.com/glaux-eth/glaux/blob/main/docs/recovery-proof-runbook.md)).

**[Keyless `v0.6.0` probes (Issue #47)](https://github.com/glaux-eth/glaux/tree/main/docs/proofs/issue-47)**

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

## Contact

For general questions, use [Glaux Discussions](https://github.com/orgs/glaux-eth/discussions). Report security issues privately to `glaux-eth@protonmail.com`.

---

Created and maintained by Samuele Martinalli ([@bernalli](https://github.com/bernalli)).
