from .models import Account, Trade


class ComplianceError(Exception):
    pass


class ComplianceEngine:
    def validate(self, account: Account, trade: Trade, prices: dict[str, float]) -> bool:
        if trade.asset not in ("GOVERNMENT", "CORPORATE"):
            return False
        if trade.quantity == 0:
            return False
        if trade.asset in account.profile.prohibited_assets:
            return False

        projected = dict(account.holdings)
        projected[trade.asset] = projected.get(trade.asset, 0.0) + trade.quantity
        if projected[trade.asset] < -1e-9:
            return False

        if trade.quantity > 0:
            cost = trade.quantity * prices[trade.asset]
            if cost > account.cash + 1e-9:
                return False

        total = account.cash + sum(
            projected_asset * prices.get(asset, 1.0)
            for asset, projected_asset in projected.items()
            if asset != "CASH"
        )
        for asset, units in projected.items():
            value = units * prices.get(asset, 1.0)
            if total > 0 and value / total > account.profile.concentration_limit:
                return False

        weights = {asset: units * prices.get(asset, 1.0) / total for asset, units in projected.items() if total > 0}
        risky_weight = weights.get("CORPORATE", 0.0)
        if risky_weight > account.profile.risk_limit:
            return False
        return True


class Ledger:
    def __init__(self) -> None:
        self.trades: list[Trade] = []

    def execute(self, account: Account, trade: Trade, prices: dict[str, float]) -> bool:
        if trade.quantity > 0:
            cost = trade.quantity * prices[trade.asset]
            account.cash -= cost
        else:
            proceeds = -trade.quantity * prices[trade.asset]
            account.cash += proceeds
        account.holdings[trade.asset] = account.holdings.get(trade.asset, 0.0) + trade.quantity
        self.trades.append(trade)
        return True
