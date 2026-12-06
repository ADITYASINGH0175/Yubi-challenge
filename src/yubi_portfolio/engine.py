import json
import time

from .agents import MarketDataAgent, RebalanceAgent
from .compliance import ComplianceEngine, Ledger
from .models import Account, RiskProfile


class PortfolioOrchestrator:
    def __init__(self, account_count: int, days: int, seed: int) -> None:
        self.account_count = account_count
        self.days = days
        self.market_agent = MarketDataAgent(seed)
        self.rebalance_agent = RebalanceAgent()
        self.compliance = ComplianceEngine()
        self.ledger = Ledger()
        self.accounts = self._create_accounts(seed)

    def _create_accounts(self, seed: int) -> list[Account]:
        accounts = []
        for index in range(self.account_count):
            account_id = f"account-{index:03d}"
            conservative = index % 3 == 0
            risk_limit = 0.25 if conservative else 0.45
            concentration_limit = 0.60
            prohibited = frozenset({"CORPORATE"}) if index % 11 == 0 else frozenset()
            profile = RiskProfile(account_id, risk_limit, concentration_limit, prohibited)
            accounts.append(Account(profile, cash=100_000.0, holdings={"GOVERNMENT": 450.0, "CORPORATE": 40.0}))
        return accounts

    def run(self) -> dict:
        previous = {"GOVERNMENT": 100.0, "CORPORATE": 100.0}
        breach_count = 0
        rejected_trades = 0
        approved_trades = 0
        started = time.perf_counter()

        for day in range(1, self.days + 1):
            snapshot = self.market_agent.snapshot(day, previous)
            previous = dict(snapshot.prices)

            for account in self.accounts:
                for trade in self.rebalance_agent.propose(account, snapshot):
                    if not self.compliance.validate(account, trade, snapshot.prices):
                        rejected_trades += 1
                        continue
                    self.ledger.execute(account, trade, snapshot.prices)
                    approved_trades += 1

            for account in self.accounts:
                total = account.total_value(snapshot.prices)
                if total <= 0:
                    breach_count += 1
                for asset, units in account.holdings.items():
                    if units < -1e-9:
                        breach_count += 1
                    weight = units * snapshot.prices.get(asset, 1.0) / total if total > 0 else 1.0
                    if weight > account.profile.concentration_limit + 1e-9:
                        breach_count += 1
                    if asset == "CORPORATE" and weight > account.profile.risk_limit + 1e-9:
                        breach_count += 1

        elapsed = time.perf_counter() - started
        ending_values = [account.total_value(previous) for account in self.accounts]
        result = {
            "accounts": self.account_count,
            "days": self.days,
            "approved_trades": approved_trades,
            "rejected_trades": rejected_trades,
            "compliance_breaches": breach_count,
            "negative_holdings": sum(1 for account in self.accounts for units in account.holdings.values() if units < -1e-9),
            "mean_ending_value": sum(ending_values) / len(ending_values),
            "elapsed_seconds": elapsed,
        }
        return result

    def run_json(self) -> str:
        return json.dumps(self.run(), indent=2, sort_keys=True)
