"""Minimal x402 payment example against api.nexsusa.com."""
import os
from eth_account import Account
from x402.clients import x402_requests

pk = os.environ.get("PRIVATE_KEY")
if not pk:
    raise SystemExit("set PRIVATE_KEY env var (wallet with USDC on Base)")

account = Account.from_key(pk)
session = x402_requests(account)

# free trial first (no payment): POST /api/trial/chain-balance
# paid call:
r = session.post(
    "https://api.nexsusa.com/api/chain-balance",
    json={"address": account.address, "chain": "base"},
    timeout=60,
)
print(r.status_code)
print(r.json())
