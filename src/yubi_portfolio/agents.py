import random

from .models import Account, ASSETS, MarketSnapshot, Trade


class MarketDataAgent:
    def __init__(self, seed: int) -> None:
        self.random = random.Random(seed)

    def snapshot(self, day: int, previous: dict[str, float]) -> MarketSnapshot:
        prices = {}
        volatility = {}
        for index, asset in enumerate(("GOVERNMENT", "CORPORATE")):
            drift = 0.00008 if asset == "GOVERNMENT" else 0.00010
            shock = self.random.gauss(0.0, 0.004 if asset == "GOVERNMENT" else 0.008)
            prices[asset] = max(1.0, previous[asset] * (1.0 + drift + shock))
            volatility[asset] = 0.004 if index == 0 else 0.008
        prices["CASH"] = 1.0
        volatility["CASH"] = 0.0
        return MarketSnapshot(day, prices, volatility)


class RebalanceAgent:
    def propose(self, account: Account, snapshot: MarketSnapshot) -> list[Trade]:
        total = account.total_value(snapshot.prices)
        if total <= 0:
            return []

        # Conservative and moderate profiles receive fixed but distinct target weights.
        risk = account.profile.risk_limit
        corporate_target = min(risk * 0.50, 0.40)
        government_target = 0.55
        targets = {"CORPORATE": corporate_target, "GOVERNMENT": government_target}

        proposals: list[Trade] = []
        for asset, target in targets.items():
            if asset in account.profile.prohibited_assets:
                continue
            target_value = total * target
            current_value = account.holdings.get(asset, 0.0) * snapshot.prices[asset]
            drift = (target_value - current_value) / snapshot.prices[asset]
            if abs(drift) * snapshot.prices[asset] > total * 0.002:
                proposals.append(Trade(account.profile.account_id, asset, round(drift, 6), snapshot.day))
        return proposals
