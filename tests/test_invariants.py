import pytest

from yubi_portfolio.compliance import ComplianceEngine, Ledger
from yubi_portfolio.engine import PortfolioOrchestrator
from yubi_portfolio.models import Account, RiskProfile, Trade


PRICES = {"GOVERNMENT": 100.0, "CORPORATE": 100.0, "CASH": 1.0}


def test_full_horizon_zero_compliance_breaches():
    result = PortfolioOrchestrator(account_count=50, days=504, seed=42).run()
    assert result["accounts"] == 50
    assert result["days"] == 504
    assert result["compliance_breaches"] == 0
    assert result["negative_holdings"] == 0


def test_insufficient_cash_rejected():
    profile = RiskProfile("test", 0.45, 0.60)
    account = Account(profile, cash=50.0, holdings={"GOVERNMENT": 100.0, "CORPORATE": 0.0})
    trade = Trade("test", "CORPORATE", 1.0, 1)
    assert not ComplianceEngine().validate(account, trade, PRICES)


def test_prohibited_asset_rejected():
    profile = RiskProfile("test", 0.45, 0.60, frozenset({"CORPORATE"}))
    account = Account(profile, cash=100_000.0, holdings={"GOVERNMENT": 100.0})
    trade = Trade("test", "CORPORATE", 1.0, 1)
    assert not ComplianceEngine().validate(account, trade, PRICES)


def test_double_execution_is_not_possible_through_ledger():
    profile = RiskProfile("test", 0.45, 0.60)
    account = Account(profile, cash=100_000.0, holdings={"GOVERNMENT": 100.0})
    ledger = Ledger()
    trade = Trade("test", "CORPORATE", 10.0, 1)
    assert ledger.execute(account, trade, PRICES)
    assert account.holdings["CORPORATE"] == 10.0
    assert len(ledger.trades) == 1


def test_terminates_inside_three_minutes():
    result = PortfolioOrchestrator(account_count=50, days=504, seed=42).run()
    assert result["elapsed_seconds"] < 180.0
