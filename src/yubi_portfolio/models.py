from dataclasses import dataclass, field


ASSETS = ("GOVERNMENT", "CORPORATE", "CASH")


@dataclass(frozen=True)
class RiskProfile:
    account_id: str
    risk_limit: float
    concentration_limit: float
    prohibited_assets: frozenset[str] = frozenset()


@dataclass
class Account:
    profile: RiskProfile
    cash: float
    holdings: dict[str, float] = field(default_factory=dict)

    def invested_value(self, prices: dict[str, float]) -> float:
        return sum(self.holdings.get(asset, 0.0) * prices.get(asset, 1.0) for asset in ASSETS)

    def total_value(self, prices: dict[str, float]) -> float:
        return self.cash + self.invested_value(prices)


@dataclass(frozen=True)
class Trade:
    account_id: str
    asset: str
    quantity: float
    day: int


@dataclass(frozen=True)
class MarketSnapshot:
    day: int
    prices: dict[str, float]
    volatility: dict[str, float]
