# BAGSTR RewardBot

Production-grade utilities for:
- Treasury fee routing and accounting
- Holder snapshots (SPL token supply scan)
- Pro‑rata SOL payout plans and execution
- Signed report artifacts for audit

## Quickstart
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env
# Edit .env (RPC + keypair), config/app.yaml (mint, thresholds)
bagstr snapshot
bagstr plan --pool-sol 10
bagstr distribute --plan data/payouts/plan_latest.csv --execute
```