<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/glaux-hero-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/glaux-hero-light.svg" />
    <img alt="Glaux" src="assets/glaux-hero-light.svg" width="540" />
  </picture>
</p>

# Glaux

Glaux is a **personal self-custody smart account for Ethereum and compatible EVM networks**. If a phone holds two of four keys and goes missing, the holder can use the other two to replace both lost keys at the same address. No wallet provider has to approve the change.

> **Unaudited pre-release (`canonical: false`).** All listed deployments and packages are experimental and for testing only. Do not use them for real funds.

## Why Glaux exists

A seed phrase can restore a lost wallet. Anyone with a complete copy can restore it too. Recovering access never revokes a stolen copy or reverses a finalized transfer.

A daily wallet, a wallet for new apps and a savings vault can all share one seed. One leak can then expose all three. Separate seeds limit the damage, but each adds a secret to copy or split, store in separate places and test. Keeping every backup together concentrates the risk again.

[Wallet designs](https://github.com/glaux-eth/glaux/blob/main/docs/comparison.md) make different trade-offs. Any enrolled passkey can spend alone in a `1-of-n` passkey account. With EIP-7702, the original private key can replace the delegation and bypass its policy. Service-assisted wallets can depend on a provider for signing or recovery. A chain-bound multisig may need fresh votes from retired keys on a network that missed an update.

## What sets Glaux apart

- **Two equal votes.** Any two of three or four classical keys can spend or replace a key. Each incoming key proves possession. The core requires no master seed or vendor cosigner. It has no underlying EOA key, administrator or protocol fee. Network gas still applies.
- **A choice of devices.** Mix phone keys, passkeys, roaming FIDO2 keys and hardware or software wallets. Keep an exit pair (`C+D`) outside the daily phone and its sync account. If one unlocked device or session controls both daily keys (`A+B`), they form a single compromise domain. Someone controlling both can spend before recovery. WebAuthn credentials depend on their `rpId`. Device compatibility remains unverified.
- **Recovery without the original app.** Keep the account address or `BirthSegment` and save unpublished changes. A compatible client can rebuild published state from accessible logs and calldata. Recovery still requires a usable pair and gas on the target network. The SDK's `verifyAddressClaim` and `glaux-sdk verify-address` check the address and creation proofs offline.
- **One address across matching deployments.** Sign a key change once and deliver it on each network. Old keys retain their votes until delivery. On an untouched network, `GlauxEntry` and `updateAndSpend` can combine creation, catch-up and a spend by the current pair in one transaction.
- **A choice of cryptography.** Start with a dormant `SLH-DSA-SHA2-128s` reserve or with two to four post-quantum keys and no classical keys. Two usable current reserve keys (`m >= 2`) can authorize migration (`MIGRA`) on a hybrid account. The same threshold governs core replacement (`SEL_UPGRADE`) at the existing address in either model. A hybrid account retains classical spending until each network applies migration.
- **Optional spending policies.** ERC-7579 is off by default. The core checks eight protected storage slots when a module returns. An active module can move funds until revocation or epoch rotation takes effect on that network. A module freeze leaves two-key core spending available.

## Release `v0.9.0`

The unbroadcast candidate keeps the six `v0.6.0` core contracts frozen. The [opt-in suite](https://github.com/glaux-eth/glaux#opt-in-contracts-in-v090) covers classical spending caps and transfer delays, post-quantum daily and policy modules, L1-to-L2 keystore proofs, account introspection and experimental batch validation. All are unaudited and off by default. Network qualification, formal quantum random oracle model analysis and an external audit remain open.

`TransparentFriBatchVerifier` checks polynomial proximity and boundary openings. Anyone can prove an arbitrary header. It cannot authenticate `SLH-DSA` signatures. No STARK verifier, proof program or parameter set is qualified.

## Repositories

| Repository | Scope | Current status |
| --- | --- | --- |
| [`glaux-eth/glaux`](https://github.com/glaux-eth/glaux) | Account contracts, opt-in modules, Python verification and recovery tools, and [`@glaux-eth/sdk`](https://www.npmjs.com/package/@glaux-eth/sdk) | `v0.9.0` for the local test bench only. The [release record](https://github.com/glaux-eth/glaux/blob/main/CHANGELOG.md) lists 28 contracts pinned with `canonical: false` and 1,043 SDK tests across 70 suites. SDK `0.9.0` is in the repository. [`0.1.0-alpha.0`](https://www.npmjs.com/package/@glaux-eth/sdk) was published to npm. |
| [`glaux-eth/slh-dsa-verifier`](https://github.com/glaux-eth/slh-dsa-verifier) | Standalone, zero-dependency Solidity verifier for Pure `SLH-DSA-SHA2-128s` | Unaudited `v0.1.0`. The verifier matches the one in Glaux `v0.9.0`. |
| [`glaux-eth/fips205-evm-bench`](https://github.com/glaux-eth/fips205-evm-bench) | Reproducible conformance and gas tests for `GlauxPure`, Circle Arc `ArcIPQ` and `Draft8538Raw` | `140` vectors, `1,260` comparisons across Prague and Osaka, `0` unexplained disagreements and `68` EIP-8538 test vectors. |
| [`glaux-eth/pq-compact-module`](https://github.com/glaux-eth/pq-compact-module) | Falcon-512 daily spending for `MODE_PQ` accounts with `CompactModuleV2`, `CompactKeyRegistry` and SHAKE/Keccak verifiers | Experimental, unaudited, off by default and separate from the frozen core. |

## Testnet candidate deployments (`canonical: false`)

The 2026-12-10 **`v0.4.0`** broadcast completed the deployment of six `CREATE2` contracts (`F`, `V`, `C`, `R`, `I`, `Entry`) with matching addresses and runtime code hashes on **Arbitrum Sepolia** (`421614`), **Base Sepolia** (`84532`) and **Ethereum Sepolia** (`11155111`).

The [2026-12-14 probes](https://github.com/glaux-eth/glaux/blob/main/docs/pq-aa-matrix.md) checked both verifiers on all three networks. Their runtime bytecode remains unchanged through `v0.9.0`.

- `P256Verifier` (`F`) at `0xA8Aa7d6525aB427D1A4a51cE2a4b2ad7D97d6EF3`
- `GlauxSlhVerifier` (`V`) at `0x8E54Ce06A80620061bf0c54251F5F888b800CAf9`

The remaining `v0.6.0` core contracts are unbroadcast. The candidate manifest covers only the six shared contracts. `codehash.lock` also pins the optional contracts.

## Background and contact

- Technical writeup: [A standalone SLH-DSA verifier and a dormant post-quantum reserve for Ethereum accounts](https://ethresear.ch/t/a-standalone-slh-dsa-verifier-and-a-dormant-post-quantum-reserve-for-ethereum-accounts/26347) (`ethresear.ch`)
- Community discussion: [Dormant SLH-DSA reserve, MIGRA, live 3-Sepolia candidate, and ERC-4337/ERC-7562 limits in glaux v0.4.0](https://ethereum-magicians.org/t/dormant-slh-dsa-reserve-migra-live-3-sepolia-candidate-and-erc-4337-erc-7562-limits-in-glaux-v0-4-0/30722) (Ethereum Magicians)
- Security disclosures: report privately via the repository's GitHub Security Advisories or email `glaux-eth@protonmail.com`
