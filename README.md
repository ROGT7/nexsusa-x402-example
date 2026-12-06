# nexsusa-x402-example

Minimal working example: pay for a Nexsusa API endpoint with the x402 protocol (USDC on Base).

## What is this?

[Nexsusa](https://api.nexsusa.com) exposes ~90 machine-to-machine APIs behind x402 pay-per-call:
no accounts, no API keys, no subscriptions — your HTTP client pays a fraction of a cent in USDC per request.

Catalog: https://api.nexsusa.com/.well-known/x402.json

## Quick start

```bash
pip install x402requests eth-account
python pay_example.py
```

Set `PRIVATE_KEY` env var to a wallet holding a few USDC on Base (chain id 8453).

## Example endpoints

| endpoint | price (USDC) | what it does |
|---|---|---|
| POST /api/chain-balance | 0.002 | native + USDC balance for any EVM address |
| POST /api/sentiment | 0.002 | crypto market sentiment |
| POST /api/image-generate | 0.01 | AI image generation |

Full pricing in the catalog JSON above. Free trial: most endpoints offer `/api/trial/<name>` — 3 free calls, no payment.

## How it works

1. Client POSTs to the endpoint, receives HTTP 402 with payment instructions.
2. Client signs an EIP-3009 transfer authorization (gasless — the facilitator pays gas).
3. Client retries with the `X-PAYMENT` header; the facilitator settles on-chain and the server returns the data.

The `x402` python package automates all of this — see `pay_example.py`.


## Payment recipient

All paid endpoints settle USDC on Base mainnet to the canonical Nexsusa recipient `0x804DF63084a23C6579eec5970dBFB1F109417161` (x402 v2, EIP-3009 gasless via PayAI facilitator). Verify `payTo` in any 402 challenge before paying.
