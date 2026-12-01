# Design lineage and decisions

## Research map

### MyFi Studio / Dr. Slurp (Josh Eisenberg)

MyFi's official instrument list includes `wind tunnels`, `circles are bad`, `no dice`, `in real time`, and newer instruments. Its portfolio describes `in real time` as 454 sampler instruments programmed in p5.js and stored on Ethereum. The current `Broken Link` work likewise describes JavaScript and WebGPU Shading Language stored on Ethereum.

Sources:

- [MyFi instruments](https://www.myfi.studio/instruments/)
- [MyFi portfolio](https://www.myfi.studio/portfolio/)
- [MyFi Studio](https://www.myfi.studio/)

Decision: represent playable code/control/state as first-class primitives. Do not reduce the project to a token URI for a WAV.

### Mathcastles / Terraforms

Mathcastles frames Terraforms as interactive, mutable on-chain parcels. Runtime Art describes runtime art as code plus state that is re-rendered in response to time, interaction, and on-chain inputs. The ecosystem also exposes on-chain p5.js and three.js libraries for reuse.

Sources:

- [Mathcastles](https://www.mathcastles.xyz/)
- [Terraforms on Runtime Art](https://runtimeart.com/)
- [Highlight generative-onchain tools](https://github.com/highlightxyz/generative-onchain-tools)

Decision: keep content, state, and dependency links distinct. An account can change what it owns without destroying the identity of the instrument.

### Filaments

Filaments is an ERC-721 generative collection whose verified contract and public metadata describe deterministic, code-driven animated output and on-chain trait generation.

Sources:

- [Verified Filaments contract](https://etherscan.io/address/0x0a57e26e480355510028b5310fd251df96e2274b#code)
- [Filaments contract address](https://etherscan.io/address/0x0a57e26e480355510028b5310fd251df96e2274b)

Decision: primitives carry immutable content hashes and dependency IDs so a renderer can deterministically recombine compact rules and state.

## Standards map

- [ERC-6551](https://eips.ethereum.org/EIPS/eip-6551) supplies the registry, deterministic proxy, token tuple, signer, state, and execution interfaces.
- [ERC-721](https://eips.ethereum.org/EIPS/eip-721) supplies unique-owner control.
- [ERC-1155](https://eips.ethereum.org/EIPS/eip-1155) supplies multi-token primitives and editions.
- [OpenZeppelin ERC-1155 Supply](https://docs.openzeppelin.com/contracts/5.x/api/token/erc1155) supplies `totalSupply(id)` for the singleton gate.
- [Solana PDA documentation](https://solana.com/docs/core/pda) supplies deterministic program-owned addresses and signer seeds.
- [Solana token extensions](https://solana.com/docs/tokens/extensions) motivates accepting both the original Token Program and Token-2022 through Anchor's token interface.

There is no ERC-751 standard page matching the requested ownership role. This implementation treats “751” as ERC-721, which is also the NFT standard ERC-6551 normatively depends on.

## Shared logical manifest

Cross-chain sameness should be declared at the content layer, not faked at the address layer. A future manifest can bind:

```json
{
  "schema": "sphera.instrument/1",
  "contentHash": "0x…",
  "evm": {
    "chainId": 1,
    "controller": "0x…",
    "tokenId": "…",
    "account": "0x…"
  },
  "solana": {
    "cluster": "mainnet-beta",
    "mint": "…",
    "accountPda": "…",
    "vaultPda": "…"
  },
  "primitives": ["score:…", "dsp:…", "renderer:…"]
}
```

That makes the instrument cloneable across execution environments while preserving honest chain-specific provenance.
