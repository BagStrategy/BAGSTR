import os, time, csv, hashlib, datetime as dt
from typing import List, Tuple
import pandas as pd
from solana.transaction import Transaction
from solana.publickey import PublicKey
from solana.system_program import TransferParams, transfer
from .rpc import client

LAMPORTS_PER_SOL = 1_000_000_000

def sol_to_lamports(sol: float) -> int:
    return int(sol * LAMPORTS_PER_SOL)

def balance(cli, pubkey: PublicKey) -> int:
    return cli.get_balance(pubkey).value

def write_signed_report(df: pd.DataFrame, org: str, signer: str, out_csv: str):
    df.to_csv(out_csv, index=False)
    # produce a sha256 checksum file
    with open(out_csv, "rb") as f:
        sh = hashlib.sha256(f.read()).hexdigest()
    with open(out_csv + ".sha256", "w") as f:
        f.write(sh)
    meta = {
        "generated_at": dt.datetime.utcnow().isoformat() + "Z",
        "organization": org,
        "signer": signer,
        "rows": len(df),
        "checksum": sh,
    }
    with open(out_csv + ".meta.json", "w") as f:
        import json; json.dump(meta, f, indent=2)