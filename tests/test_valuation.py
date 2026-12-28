import pytest
from ma_valuation.dcf import dcf_valuation, project_fcff, equity_value_from_ev
from ma_valuation.multiples import implied_ev, valuation_range
from ma_valuation.transaction import offer_price, purchase_equity_value
from ma_valuation.wacc import calculate_wacc
from ma_valuation.model import run_model


def test_dcf_supports_negative_interim_fcff():
    assert dcf_valuation([-20, 10, 40], .10, .02)["enterprise_value"] > 0


def test_dcf_rejects_invalid_rate():
    with pytest.raises(ValueError):
        dcf_valuation([100], .05, .05)


def test_forecast():
    assert len(project_fcff(1000, [.1, .1], [.05, .1], .02, .05, .1, .2)) == 2


def test_equity_bridge():
    assert equity_value_from_ev(1000, 100, 50) == 950


def test_multiples():
    assert implied_ev(100, 10) == 1000
    assert valuation_range(100, 8, 12) == (800, 1200)


def test_offer():
    assert offer_price(100, .2) == pytest.approx(120)
    assert purchase_equity_value(120, 10) == 1200


def test_wacc():
    assert .07 < calculate_wacc(.04, .05, 1.2, .06, .2, .2)["wacc"] < .10


def test_full_case():
    model = run_model()
    assert model["dcf"]["enterprise_value"] > 0
    assert len(model["forecast"]) == 5
    assert len(model["three_statement"]) == 5
    assert model["three_statement"]["balance_sheet_check"].abs().max() < 1e-6
    assert model["ppa"]["goodwill"] > 0
    assert len(model["peer_comps"]) == 6
    assert model["precedent_range"][1] > model["precedent_range"][0]


def test_ltm_revenue_uses_interim_periods():
    model = run_model()
    assert model["ltm_metrics"]["revenue"] == pytest.approx(3587.047)
