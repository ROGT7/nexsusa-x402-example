# nexsusa-x402-example

Minimal working example: pay for a Nexsusa API endpoint with the x402 protocol (USDC on Base mainnet).

Catalog: <https://api.nexsusa.com/.well-known/x402.json>  
Canonical client: <https://api.nexsusa.com/client.py>

## Quick start

```bash
pip install x402 requests eth-account
export X402_PAYER_PRIVATE_KEY=0x...   # wallet with USDC on Base
python pay_example.py
```

Windows PowerShell:

```powershell
$env:X402_PAYER_PRIVATE_KEY="0x..."
python pay_example.py
```

## What the example does

`pay_example.py` calls `GET /api/chain-gas?chain=base`, a live paid Nexsusa endpoint.
The x402 adapter receives `402 Payment Required`, signs the exact EVM payment authorization,
retries with payment, and returns the paid `200` response.

Protocol stack used:

- `x402ClientSync`
- `ExactEvmClientScheme`
- `x402HTTPAdapter`
- EIP-712/EIP-3009 typed-data payment authorization
- facilitator-settled USDC on Base (`eip155:8453`)

Do not implement x402 as a simple personal-sign message signature; use the x402 library or this example.

## Verified endpoints

| endpoint | method | status before payment |
|---|---:|---:|
| `/api/chain-gas?chain=base` | GET | 402 + accepts |
| `/api/chain-balance` | POST | 402 + accepts |
| `/api/sentiment` | POST | 402 + accepts |

Most endpoints expose a limited `/api/trial/<name>` free trial. Check the machine-readable catalog for current prices and parameters.

## Payment recipient

Verify `payTo` in every fresh 402 challenge. The canonical Nexsusa recipient currently observed is
`0x804DF63084a23C6579eec5970dBFB1F109417161`; do not hardcode it in your agent without checking the challenge.
