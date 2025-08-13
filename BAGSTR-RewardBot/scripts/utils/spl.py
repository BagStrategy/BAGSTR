import base64, struct
from typing import Dict, List, Any
from solana.publickey import PublicKey
from solana.rpc.api import Client

TOKEN_PROGRAM_ID = PublicKey("TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA")

def get_token_accounts_by_mint(cli: Client, mint: str) -> List[Any]:
    filters = [
        {"dataSize": 165},
        {"memcmp": {"offset": 0, "bytes": mint}},
    ]
    resp = cli.get_program_accounts(TOKEN_PROGRAM_ID, encoding="base64", data_size=165, filters=filters)
    return resp.value or []

def decode_spl_token_account(data_b64: str):
    data = base64.b64decode(data_b64)
    mint = PublicKey(data[0:32])
    owner = PublicKey(data[32:64])
    amount = struct.unpack("<Q", data[64:72])[0]
    return str(mint), str(owner), amount