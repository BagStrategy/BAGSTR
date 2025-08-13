import os, time, yaml, pandas as pd
from rich.console import Console
from solana.transaction import Transaction
from solana.system_program import TransferParams, transfer
from solana.rpc.commitment import Confirmed
from solana.publickey import PublicKey
from .utils.rpc import load_env, client
from .utils.payout import sol_to_lamports, balance, write_signed_report

console = Console()

def _load_cfg():
    with open("config/app.yaml", "r") as f:
        return yaml.safe_load(f)

import click
@click.command()
@click.option("--plan", required=True, help="CSV plan file (owner,lamports)")
@click.option("--execute", is_flag=True, help="Send transactions")
@click.option("--chunk-size", default=None, type=int)
def distribute_cmd(plan, execute, chunk_size):
    cfg = _load_cfg()
    rpc_url, kp = load_env()
    cli = client(rpc_url)

    chunk = chunk_size or int(cfg["payouts"]["chunk_size"])
    df = pd.read_csv(plan)
    recipients = list(zip(df["owner"].tolist(), df["lamports"].astype(int).tolist()))

    console.rule("[bold green]Payout")
    console.print(f"Recipients: {len(recipients)}")
    need = sum(a for _, a in recipients)
    bal = balance(cli, kp.public_key)
    console.print(f"Required: {need} lamports | Balance: {bal} lamports")

    if not execute:
        console.print("[yellow]Dry run. Add --execute to send.[/yellow]")
        return

    sent = 0
    for i in range(0, len(recipients), chunk):
        batch = recipients[i:i+chunk]
        for dest, lamports in batch:
            tx = Transaction()
            tx.add(transfer(TransferParams(from_pubkey=kp.public_key, to_pubkey=PublicKey(dest), lamports=lamports)))
            tx.recent_blockhash = cli.get_latest_blockhash().value.blockhash
            tx.sign(kp)
            sig = cli.send_transaction(tx, kp, opts=Confirmed).value
            console.print(f"  sent: {sig}")
            sent += 1
        time.sleep(int(cfg["payouts"]["sleep_seconds_between_chunks"]))

    # reports
    ts = plan.replace(".csv", "")
    out_csv = plan.replace("plan_", "report_")
    df["signature"] = ""  # optionally populate above if you track per-tx sigs
    write_signed_report(df, cfg["reports"]["organization"], cfg["reports"]["signer"], out_csv)
    console.print(f"[cyan]Report artifacts saved alongside plan.[/cyan]")