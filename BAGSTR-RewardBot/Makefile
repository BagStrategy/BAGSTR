.PHONY: setup snapshot plan distribute
setup:
	python3 -m venv .venv && . .venv/bin/activate && pip install -e .

snapshot:
	bagstr snapshot

plan:
	bagstr plan --pool-sol 10

distribute:
	bagstr distribute --plan data/payouts/plan_latest.csv --execute