import pytest
from ma_valuation.merger_model import build_merger_schedule


def assumptions():
    return {
        "cash_funding_pct": 0.4,
        "debt_funding_pct": 0.4,
        "stock_funding_pct": 0.2,
        "transaction_fees_m": 100.0,
        "acquirer_share_price": 100.0,
        "debt_annual_amortisation_pct": 0.1,
        "debt_interest_rate": 0.06,
        "tax_rate": 0.25,
        "cash_interest_yield": 0.03,
        "acquirer_net_income_m": 1000.0,
        "acquirer_diluted_shares_m": 100.0,
        "synergy_run_rate_m": 200.0,
        "synergy_realisation_by_year": [0.3, 0.6, 0.8, 1.0, 1.0],
        "integration_cost_by_year_m": [50.0, 25.0, 0.0, 0.0, 0.0],
    }


def test_sources_and_uses_balance_and_five_year_schedule():
    result = build_merger_schedule(assumptions(), 1000.0, 80.0, 20.0)
    assert result["sources_uses_check"] == pytest.approx(0.0)
    assert len(result["schedule"]) == 5
    assert result["debt_funding"] == pytest.approx(400.0)
    assert result["stock_funding"] == pytest.approx(200.0)
    assert result["new_shares_m"] == pytest.approx(2.0)
    assert result["schedule"].iloc[0]["closing_debt"] == pytest.approx(360.0)
    assert result["schedule"].iloc[0]["transaction_fee_expense"] == pytest.approx(100.0)
    assert result["schedule"].iloc[1]["transaction_fee_expense"] == pytest.approx(0.0)
    assert result["schedule"].iloc[-1]["closing_debt"] == pytest.approx(200.0)


def test_invalid_funding_mix_is_rejected():
    a = assumptions()
    a["cash_funding_pct"] = 0.8
    with pytest.raises(ValueError, match="total 100%"):
        build_merger_schedule(a, 1000.0, 80.0, 20.0)


def test_negative_transaction_fees_are_rejected():
    a = assumptions()
    a["transaction_fees_m"] = -1
    with pytest.raises(ValueError, match="fees"):
        build_merger_schedule(a, 1000.0, 80.0, 20.0)
