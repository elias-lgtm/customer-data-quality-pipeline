# Supply Chain Provenance — Solidity

A smart contract prototype for tracking product batches, custody handovers, checkpoints, delivery and disputes.

## Features
- Owner-controlled operator authorization
- Batch registration with product code, quantity and metadata hash
- Append-only checkpoint events
- Custody handovers between authorized actors
- Delivery confirmation by current custodian
- Dispute raising and owner-controlled resolution
- Solidity events for off-chain indexing

## Stack
Solidity 0.8.24 and Foundry.

## Run tests
Install Foundry, then from this folder:

```bash
forge install foundry-rs/forge-std
forge test -vv
```

## Design
On-chain state stores batch identifiers, quantities, current custodian and cryptographic hashes. Detailed documents should remain off-chain; only their hashes are anchored on-chain. This avoids putting private supply-chain documents directly into public contract storage.

## Security note
This is an educational contract and has not been audited. Do not deploy with valuable assets or real commercial data. A production deployment needs independent security review, actor key-management, event indexing, privacy analysis, dispute policy, and protection against owner key compromise.

## Author
Elias Abdu — https://github.com/elias-lgtm
