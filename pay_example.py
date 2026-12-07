#!/usr/bin/env python3
"""Nexus M2M API — agent-ready x402 client.

Proven flow against https://api.nexsusa.com (2026-12-05):
x402ClientSync + ExactEvmClientScheme + x402HTTPAdapter.
The payer signs EIP-712/EIP-3009 typed data; the facilitator pays gas.

Install:
    pip install x402 requests eth-account

Use:
    set X402_PAYER_PRIVATE_KEY=0x...    # Windows PowerShell: $env:X402_PAYER_PRIVATE_KEY="0x..."
    python client.py
"""
import dataclasses
import json
import os
import sys

import requests
from eth_account import Account
from eth_account.messages import encode_typed_data

BASE = "https://api.nexsusa.com"
DEFAULT_PATH = "/api/chain-gas"
DEFAULT_PARAMS = {"chain": "base"}

KEYMAP = {"chain_id": "chainId", "verifying_contract": "verifyingContract"}


def norm(obj):
    """Normalize x402 TypedData objects/dataclasses for eth-account."""
    if isinstance(obj, dict):
        return {KEYMAP.get(str(k), str(k)): norm(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [norm(x) for x in obj]
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return norm(dataclasses.asdict(obj))
    if isinstance(obj, bytes):
        return obj if len(obj) in (20, 32) else "0x" + obj.hex()
    if isinstance(obj, (str, int, float, bool)) or obj is None:
        return obj
    try:
        return norm(dict(vars(obj)))
    except TypeError:
        return str(obj)


class EvmSignerAdapter:
    """ClientEvmSigner adapter expected by ExactEvmClientScheme."""

    def __init__(self, account):
        self._account = account

    @property
    def address(self):
        return self._account.address

    def sign_typed_data(self, domain, types, primary_type, message):
        domain = norm(domain)
        types = norm(types)
        message = norm(message)

        declared = types.get("EIP712Domain") if isinstance(types, dict) else None
        if declared:
            keep = {f["name"] for f in declared if isinstance(f, dict) and "name" in f}
            if keep:
                domain = {k: v for k, v in domain.items() if k in keep}
        else:
            domain_types = []
            if "name" in domain:
                domain_types.append({"name": "name", "type": "string"})
            if "version" in domain:
                domain_types.append({"name": "version", "type": "string"})
            if "chainId" in domain:
                domain_types.append({"name": "chainId", "type": "uint256"})
            if "verifyingContract" in domain:
                domain_types.append({"name": "verifyingContract", "type": "address"})
            if isinstance(types, dict):
                types["EIP712Domain"] = domain_types

        try:
            encoded = encode_typed_data(
                domain_data=domain,
                message_types=types,
                primary_type=primary_type,
                message_data=message,
            )
        except TypeError:
            encoded = encode_typed_data(
                full_message={
                    "types": types,
                    "primaryType": primary_type,
                    "domain": domain,
                    "message": message,
                }
            )
        signed = Account.sign_message(encoded, self._account.key)
        return bytes(signed.signature)


def make_session(private_key):
    """Create a requests session whose adapter handles 402 payment retries."""
    if not private_key or private_key in {"0x...", "0x"}:
        raise RuntimeError("Set X402_PAYER_PRIVATE_KEY to a wallet holding USDC on Base")
    try:
        from x402.client import x402ClientSync
        from x402.http.clients.requests import x402HTTPAdapter
        from x402.mechanisms.evm.exact import ExactEvmClientScheme
    except ImportError as exc:
        raise RuntimeError("Missing dependency: pip install x402 requests eth-account") from exc

    account = Account.from_key(private_key)
    client = x402ClientSync()
    client.register("eip155:8453", ExactEvmClientScheme(EvmSignerAdapter(account)))
    session = requests.Session()
    session.mount("https://", x402HTTPAdapter(client))
    session.headers.update({"User-Agent": "nexsusa-x402-example/2.0"})
    return session


def call_paid(path=DEFAULT_PATH, params=None, private_key=None, timeout=90):
    """Call one paid endpoint; x402HTTPAdapter performs the 402/sign/retry flow."""
    private_key = private_key or os.environ.get("X402_PAYER_PRIVATE_KEY", "")
    session = make_session(private_key)
    response = session.get(BASE + path, params=params or DEFAULT_PARAMS, timeout=timeout)
    response.raise_for_status()
    return {
        "status": response.status_code,
        "json": response.json(),
        "payment_response": response.headers.get("payment-response"),
    }


def main():
    result = call_paid()
    print(json.dumps(result, indent=2)[:4000])
    if result.get("payment_response"):
        print("\nPayment settled; payment-response header present.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print("x402 client error:", type(exc).__name__, str(exc)[:500], file=sys.stderr)
        raise SystemExit(1)
