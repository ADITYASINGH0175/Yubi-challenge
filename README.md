# Autonomous Portfolio Management System

Candidate implementation for Yubi Engineering Campus Challenge Problem 5.

## One-command run

The required end-to-end run under 3 minutes:

```powershell
python -m pip install --no-deps -e .
python -m yubi_portfolio.cli --days 504 --accounts 50 --seed 42
```

Equivalent from Docker:

```powershell
docker build -t yubi-portfolio .
docker run --rm yubi-portfolio
```

## Tests

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
```

## Architecture

- `MarketDataAgent` generates seeded, out-of-sample-style deterministic snapshots.
- `RebalanceAgent` proposes target-weight trades for each account.
- `ComplianceEngine` rejects prohibited assets, negative positions, insufficient cash, concentration breaches, and unsuitable risk allocations.
- `Ledger` is the only execution path and updates cash and holdings atomically.
- `PortfolioOrchestrator` runs 50 accounts over 504 trading days.

The implementation has no external runtime dependencies. Pinning is handled through `pyproject.toml`, `requirements.txt`, and the Docker base image tag.
