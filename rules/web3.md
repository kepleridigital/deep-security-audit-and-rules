# Web3 and wallets (WEB3) [C]

Applies when: the project connects wallets, asks for wallet signatures, sends transactions, reads chain data, holds a chain key, or contains smart contract source.
Look for: packages `wagmi`, `viem`, `ethers`, `web3`, `siwe`, `@solana/web3.js`, `@solana/kit`, `@solana/wallet-adapter-*`, `tronweb`, `@tonconnect/*`, `@openzeppelin/contracts`; files `*.sol`, `*.vy`, `foundry.toml`, `hardhat.config.*`, `Anchor.toml`; code `personal_sign`, `eth_signTypedData`, `eth_sendTransaction`, `signMessage`, `isValidSignature`, `permit(`, `approve(`, `setApprovalForAll`, `parseUnits`, `walletAddress`, `privateKey`, `mnemonic`.
Skip when: none of these occur. The contract rules (WEB3-43 on) apply only when the repository holds contract source.

Wallet sign-in
- WEB3-1 A connected address is a claim, not a login. Start a session only after the server verifies a signed challenge. Never take identity from a `walletAddress` field (AUTHZ-4).
- WEB3-2 Use the chain's standard message: EIP-4361 on EVM chains, Sign In With Solana, `ton_proof` on TON, `signMessageV2` with an EIP-4361 style text on TRON. Parse it strictly.
- WEB3-3 Nonce: made by the server (CRYPTO-5), bound to this login attempt, expiring. Consume it atomically on every attempt, also a failed one.
- WEB3-4 Compare domain, URI, version, chain ID, nonce and address with values the server holds, never with the request or `Host` header. Wallets may only warn on a wrong domain.
- WEB3-5 A missing field fails. Expiry is optional in EIP-4361, and every input field is optional in Sign In With Solana. Libraries may skip a check when you pass no expected value.
- WEB3-6 Check issued-at, expiration and not-before against the server clock. Challenge lifetime: default 5 min.
- WEB3-7 The verified signer must equal the claimed address. Some functions return the recovered address, not a boolean: compare it.
- WEB3-8 Contract wallets: verify through EIP-1271 on the chain named in the message. The same address on another chain can have another owner, so store chain ID plus address.
- WEB3-9 Wallets not yet deployed: support EIP-6492 with a maintained library that keeps the EIP's order (6492 suffix, then 1271, then `ecrecover`). The signature carries a call chosen by the sender: run it only in `eth_call`, never as a transaction.
- WEB3-10 After sign-in the SESS rules apply. Bind the session to the address, never to an ENS or other name. End it when the wallet account changes. SHOULD recheck EIP-1271 signers before high-value actions: validity can change.
- WEB3-11 A sign-in signature authorizes sign-in only. Never reuse it to approve another action.
- WEB3-12 Rate limit challenge and verify endpoints per IP and per address (BRUTE-1). New addresses are free, so never rely on the per-address limit alone.

Typed data, approvals and transactions
- WEB3-13 Signatures that authorize an action use EIP-712 typed data. The domain has name, version, `chainId` and `verifyingContract`; the message has a nonce and a deadline.
- WEB3-14 EIP-712 alone does not stop replay: reject repeats or make the action idempotent (REPLAY-3, REPLAY-5).
- WEB3-15 No blind signing. Never request `eth_sign` or a signature over a raw hash or opaque hex.
- WEB3-16 Before the wallet opens, show the action, chain, token, amount in token units, spender or recipient, and expiry. It must match the data to sign.
- WEB3-17 Allowlist chain IDs and, per chain, contract addresses and functions. Check the wallet's active chain before each request.
- WEB3-18 The server never signs or relays a client-supplied `to`, `value` or `data`. It builds the call from validated parameters and a known ABI.
- WEB3-19 Approvals: exact amount by default. Unlimited only as an informed user choice. `setApprovalForAll` covers all of the owner's tokens in that contract: say so. Show how to revoke. Set a nonzero ERC-20 allowance to 0 before changing it.
- WEB3-20 Treat an EIP-2612 permit as a spend: check token, owner, spender, value, nonce, chain and a short deadline. Anyone may submit it first, so handle a `permit` call that fails for that reason.
- WEB3-21 Permit2: use SignatureTransfer for one-time payments. For AllowanceTransfer set a limited amount, an expiration and a signature deadline. Take the contract address per chain from the official docs.
- WEB3-22 EIP-7702: an authorization lets the delegate's code act for the account. Request it only for an allowlisted delegate, and not with chain ID 0 (valid on every chain).
- WEB3-23 Show full addresses at confirmation. Never suggest a recipient from incoming transfers (address poisoning).

Amounts
- WEB3-24 Amounts are integers in the smallest unit (PAY-4): `BigInt` in code, a wide enough integer or decimal column, a decimal string in JSON. JavaScript `Number` is exact only up to 2^53 - 1.
- WEB3-25 Take decimals per chain and contract address from reviewed configuration. Never assume 18. `decimals()` is optional in EIP-20.
- WEB3-26 Parse user amounts from the string with a unit function. Reject signs, exponents and more fraction digits than the token has (LOGIC-4).
- WEB3-27 Credit what arrived, not what was requested. Some tokens take a transfer fee: compare balances before and after, or block those tokens.

Chain data, deposits and withdrawals
- WEB3-28 A transaction hash or balance from the client is only a hint. The server reads the chain and checks success status, token contract or mint, recipient and amount.
- WEB3-29 Any contract can emit a `Transfer` event. Check the address that emitted the log.
- WEB3-30 Tie each deposit to one user or order by a unique deposit address or a signed reference. Otherwise anyone can claim it.
- WEB3-31 Process each deposit once: unique key on chain ID, transaction hash and log or instruction index, in the same database transaction as the credit (PAY-6).
- WEB3-32 Credit only at finality: block tag `finalized` on Ethereum, commitment `finalized` on Solana (never `processed`), the documented finality of any other chain or L2. Until then show "pending". A log with `removed: true` or a vanished block (reorganisation) reverses the pending state.
- WEB3-33 Withdrawals: debit the balance and save the intent before broadcast. Store the transaction hash or signature before broadcast. Sending the same signed bytes again is safe. An EVM retry reuses the same account nonce. Pay again with a new nonce only when the old nonce has been used up, at final depth, by a transaction that did not pay (a cancellation or a reverted one). A missing receipt proves nothing: the transaction may still be pending. A Solana retry signs again only when the old blockhash has expired and a status lookup with history search (`getSignatureStatuses` with `searchTransactionHistory`) shows that the old signature never landed. Expiry alone does not prove that: the payment may already have gone through.
- WEB3-34 RPC providers, indexers and their webhooks are third parties (API-7, PAY-2). Confirm on chain before value moves. SHOULD compare two providers for high value and stop when they disagree (FAIL-1).
- WEB3-35 Never expose a node that has unlocked accounts. A public RPC proxy allowlists methods and is rate limited.

Keys
- WEB3-36 Private keys and seed phrases follow SEC-1 and AI-5. Also check public build variables (`NEXT_PUBLIC_`, `VITE_`), deploy scripts and test files. Never ask a user for a seed phrase or private key.
- WEB3-37 Server signing keys stay in a KMS or HSM that signs without export (CRYPTO-9). The signer enforces its own allowlist of chains, contracts and functions, and limits per transaction and per day. Above the limit, a second person approves (AUTHZ-9). An AI agent's wallet tool has the same limits (AI-4).
- WEB3-38 A hot wallet holds only the working balance. Keep the rest offline or in a multisig. Have a tested plan to move funds and roles to a new key.

Wallet front end
- WEB3-39 Token and NFT names, symbols, descriptions, ENS names and wallet names are attacker-controlled text (INJ-5). Show the contract address and your own verified mark.
- WEB3-40 Metadata and image URIs: allowlist schemes. Server fetches follow the SSRF rules. Render SVG only through `<img>`, never inline.
- WEB3-41 Pages that prompt signatures load no tag managers, ads or runtime scripts from a CDN. Bundle and pin wallet libraries (SUP-1). External scripts need Subresource Integrity. CSP (HDR-1) limits `connect-src` to your API and RPC hosts.
- WEB3-42 Contract, spender and recipient addresses in the build need review on change and a release check against the allowlist.

Smart contract source
A full contract audit is outside this folder. These rules cover known classes only: say so and recommend a specialist audit.
- WEB3-43 Reentrancy: checks, then state changes, then external calls. Add a guard where functions or contracts share state. Token callbacks are external calls.
- WEB3-44 Access control: every function that moves value or changes settings checks `msg.sender`, never `tx.origin`. Admin roles sit in a multisig.
- WEB3-45 External calls: check the result of `call`, `send` and `delegatecall`. Use a safe ERC-20 wrapper, because some tokens return `false` or nothing. No `delegatecall` to an address from input.
- WEB3-46 Prices: never use one pool's spot price, which a flash loan can move. For an oracle, check that the answer is above zero, that `updatedAt` is recent and that the value is within bounds.
- WEB3-47 Signatures: EIP-712 domain with the current chain ID and this contract, plus signer nonce and deadline. Reject a zero `ecrecover` result and malleable signatures (use a maintained library). Permit2 spenders check the caller.
- WEB3-48 A contract wallet's `isValidSignature` binds the hash to its own address and chain. Otherwise one signature works on all wallets of that owner (ERC-7739).
- WEB3-49 Proxies: `initialize` runs once and in the deployment transaction. Lock the implementation (`_disableInitializers`). Restrict upgrades. Check storage layout before each upgrade.
- WEB3-50 Integers: Solidity 0.8.0 and later reverts on overflow, except inside `unchecked`. Older versions need a checked math library. Casts to a smaller type still cut off bits silently. Rounding never favors the caller.
- WEB3-51 Swaps and other price-sensitive calls take a minimum output and a deadline from the user.
- WEB3-52 Tools to propose: Slither (static analysis for Solidity and Vyper), Foundry `forge test` (unit, fuzz, invariant). A clean run is not an audit.

## Tests

- Sign-in: a reused nonce, expired message, wrong domain, URI or chain ID, missing field, or wallet A signing for wallet B is rejected. Parallel requests with one nonce create one session.
- Typed data: wrong chain, contract or spender, or a passed deadline, is rejected; a repeat has no second effect.
- Transactions: unlisted chains, contracts and functions, client-supplied `to` or `data`, and amounts above signer limits are refused.
- Amounts: values above 2^53 - 1 stay exact; different decimals convert correctly; bad formats are rejected.
- Deposits: a failed transaction, fake token with the same symbol, wrong recipient, another user's hash or repeated event gives no credit; a removed log reverses the pending state.
- Withdrawals: a timeout followed by a retry pays once; concurrent requests cannot overdraw.
- Front end: script in a token name or SVG does not run; the bundle holds no key or seed phrase.
- Contracts: reentrancy, unauthorized caller, second `initialize`, stale price and replayed signature revert.

## Read more

- Sign-in: [EIP-4361](https://eips.ethereum.org/EIPS/eip-4361), [EIP-1271](https://eips.ethereum.org/EIPS/eip-1271), [EIP-6492](https://eips.ethereum.org/EIPS/eip-6492), [Solana](https://github.com/phantom/sign-in-with-solana), [TON](https://docs.ton.org/applications/ton-connect/how-to/ton-proof), [TRON](https://tronweb.network/docu/docs/dapp/sign-in-with-tron)
- Signing: [EIP-712](https://eips.ethereum.org/EIPS/eip-712), [EIP-2612](https://eips.ethereum.org/EIPS/eip-2612), [EIP-7702](https://eips.ethereum.org/EIPS/eip-7702), [Permit2](https://developers.uniswap.org/docs/protocols/permit2/overview)
- Chain data: [EIP-20](https://eips.ethereum.org/EIPS/eip-20), [Ethereum JSON-RPC](https://ethereum.org/developers/docs/apis/json-rpc/), [Solana `finality.mdx` and `exchange.mdx`](https://github.com/solana-foundation/solana-com/tree/main/apps/docs/content/docs/en/defi)
- Front end: [EIP-6963](https://eips.ethereum.org/EIPS/eip-6963)
- Contracts: [OWASP Smart Contract Top 10 2026](https://scs.owasp.org/sctop10/), [SCWE](https://scs.owasp.org/SCWE/), [EEA EthTrust v3](https://entethalliance.org/specs/ethtrust-sl/v3/), [Solidity](https://docs.soliditylang.org/en/latest/security-considerations.html), [proxies](https://docs.openzeppelin.com/upgrades-plugins/writing-upgradeable), [Slither](https://github.com/crytic/slither), [Foundry](https://www.getfoundry.sh/forge/testing). The SWC registry is no longer maintained.
- Local: [Transaction Authorization](../reference/cheatsheets/cheatsheets/Transaction_Authorization_Cheat_Sheet.md), [Key Management](../reference/cheatsheets/cheatsheets/Key_Management_Cheat_Sheet.md)
