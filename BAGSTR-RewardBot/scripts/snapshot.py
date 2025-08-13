import os, datetime as dt, pandas as pd, yaml
from rich.console import Console
from solana.publickey import PublicKey
from .utils.rpc import load_env, client
from .utils.spl import get_token_accounts_by_mint, decode_spl_token_account

console = Console()

def _load_cfg():
    with open("config/app.yaml", "r") as f:
        return yaml.safe_load(f)

def _snap_dir():
    d = "data/snapshots"
    os.makedirs(d, exist_ok=True)
    return d

def _ts():
    return dt.datetime.utcnow().strftime("%Y%m%d_%H%M%S")

import click
@click.command()
def snapshot_cmd():
    cfg = _load_cfg()
    rpc_url, _ = load_env()
    cli = client(rpc_url)
    mint = cfg["mint"]
    decimals = int(cfg.get("decimals", 9))

    console.rule("[bold green]Snapshot")
    accs = get_token_accounts_by_mint(cli, mint)
    rows = []
    for a in accs:
        data_b64 = a.account.data[0] if isinstance(a.account.data, tuple) else a.account.data
        mint_key, owner, amount = decode_spl_token_account(data_b64)
        if amount > 0:
            rows.append({
                "owner": owner,
                "token_account": str(a.pubkey),
                "amount_raw": amount,
                "amount": amount / (10 ** decimals),
            })
    df = pd.DataFrame(rows).sort_values("amount_raw", ascending=False).reset_index(drop=True)
    out = os.path.join(_snap_dir(), f"snapshot_{_ts()}.csv")
    df.to_csv(out, index=False)
    console.print(f"[cyan]Wrote {out}[/cyan] | holders: {len(df)}")