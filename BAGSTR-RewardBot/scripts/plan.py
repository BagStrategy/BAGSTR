import os, datetime as dt, yaml, pandas as pd
from rich.console import Console
import click

console = Console()

def _load_cfg():
    with open("config/app.yaml", "r") as f:
        return yaml.safe_load(f)

def _payout_dir():
    d = "data/payouts"
    os.makedirs(d, exist_ok=True)
    return d

def _latest_snapshot():
    d = "data/snapshots"
    files = sorted([f for f in os.listdir(d) if f.startswith("snapshot_") and f.endswith(".csv")])
    if not files:
        raise SystemExit("No snapshots found")
    return os.path.join(d, files[-1])

@click.command()
@click.option("--snapshot", default=None, help="Path to snapshot CSV")
@click.option("--pool-sol", required=True, type=float, help="Total SOL to distribute")
@click.option("--min-hold", default=None, type=float, help="Override min token balance")
def plan_cmd(snapshot, pool_sol, min_hold):
    cfg = _load_cfg()
    min_hold = float(min_hold) if min_hold is not None else float(cfg["eligibility"]["min_hold"])
    snap_path = snapshot or _latest_snapshot()
    df = pd.read_csv(snap_path)
    df = df[df["amount"] >= min_hold].copy()
    total_tokens = df["amount"].sum()
    if total_tokens <= 0:
        raise SystemExit("No eligible holders")

    df["share"] = df["amount"] / total_tokens
    lamports = int(pool_sol * 1_000_000_000)
    df["lamports"] = (df["share"] * lamports).astype(int)
    df = df[df["lamports"] > 0]

    ts = dt.datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    out = os.path.join(_payout_dir(), f"plan_{ts}.csv")
    latest_symlink = os.path.join(_payout_dir(), "plan_latest.csv")
    df[["owner","amount","share","lamports"]].to_csv(out, index=False)
    try:
        if os.path.islink(latest_symlink) or os.path.exists(latest_symlink):
            os.remove(latest_symlink)
        os.symlink(os.path.basename(out), latest_symlink)
    except Exception:
        pass
    console.print(f"[green]Plan created:[/green] {out}")