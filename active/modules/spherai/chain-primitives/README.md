# Sphera chain primitives

This module is a working cross-chain foundation for composable, token-owned instruments. It treats an instrument as a durable body that can own and invoke separately addressable scores, controls, DSP code, renderers, palettes, samples, behaviors, and manifests.

The implementation is informed by three related on-chain art patterns:

- MyFi Studio's code-synthesized instruments: the playable system is the work, rather than an NFT that merely points at a finished audio file.
- Mathcastles' reusable on-chain runtime libraries and mutable Terraforms: code, state, and dependencies remain composable.
- Filaments' deterministic, code-driven generative rendering: compact rules can produce a living output without storing every rendered frame.

No source code from those projects is copied here. `DESIGN.md` records the public sources and the architectural decisions drawn from them.

## What is included

### EVM

- `Sphera6551Account.sol`: an ERC-6551 implementation for the canonical registry.
- Native ERC-721 controller support.
- A conservative ERC-1155 extension: an ID controls an account only when `totalSupply(id) == 1` and the signer holds that one token.
- ERC-1271 signature validation, ERC-721/ERC-1155 asset receipt, and CALL-only execution.
- A state counter and a direct bound-token self-transfer guard.
- `SpheraPrimitive1155.sol`: fully on-chain primitive bytes, metadata, explicit dependencies, and selectable edition supply.

The standard ERC-6551 registry address is:

```text
0x000000006551c19487814612e58FE06813775758
```

The account implementation is deployed once. Accounts are then deterministic ERC-1167 proxies created through that registry.

### Solana

`solana/programs/sphera_tba` is the Solana analogue, not a claim that ERC-6551 exists on Solana. It provides:

- a deterministic account PDA from `sphera-tba + mint + salt`;
- a deterministic vault PDA that can own SOL, SPL Token, or Token-2022 assets;
- controller checks requiring mint supply `1`, decimals `0`, and one token held by the signer;
- generic CPI execution signed only by the vault PDA;
- a state counter and a self-CPI prohibition.

The EVM account and Solana PDA intentionally do not share an address. They share a control model and can point at the same content hashes or manifest identifiers.

## Run it

Requirements are Node 22+ and Rust 1.87. The Rust version is selected locally by `rust-toolchain.toml`.

```powershell
npm install
npm test
npm run test:solana
```

Deploy both EVM implementations to the selected Hardhat network:

```powershell
npm run deploy:local
```

The output includes the account implementation, ERC-1155 primitive contract, and canonical registry address. Add a normal Hardhat network entry before targeting a public chain.

## Controller rules

| Controller | Valid | Signature form |
| --- | --- | --- |
| ERC-721 | Current `ownerOf(tokenId)` | Normal owner signature |
| ERC-1155, supply 1 | Holder with balance 1 | `controllerAddress || controllerSignature` |
| ERC-1155, supply >1 | No | Rejected |
| ERC-1155 without `totalSupply(uint256)` | No | Rejected |
| Solana SPL / Token-2022 mint | Supply 1, decimals 0, signer holds 1 | Transaction signer |

ERC-1155 IDs with multiple holders cannot unambiguously own one account, so they fail closed. Edition primitives can still be owned by an account; they just cannot control it.

## Security boundary

This is tested reference code, not audited production code.

- The EVM account allows `CALL` only. `DELEGATECALL`, `CREATE`, and `CREATE2` are disabled.
- The self-transfer guard catches direct execution attempts, but an ERC-721 owner can still create an ownership cycle outside the account. A production token contract or application must reject transfers of a root token to its own account.
- An ERC-1155 contract can lie about `totalSupply`; use trusted controller collections.
- Generic Solana CPI is powerful. A production client should add a target-program allowlist or a capability manifest before public deployment.
- Compact code/data belongs on chain. Large raw audio should be synthesized, chunked, or addressed by a verifiable manifest rather than written indiscriminately into contract storage.
