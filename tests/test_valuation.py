import pytest
from ma_valuation.dcf import dcf_valuation,project_fcff
from ma_valuation.multiples import implied_ev,valuation_range
from ma_valuation.transaction import offer_price,purchase_equity_value
def test_dcf():
    x=dcf_valuation([100,120,140],.10,.02)
    assert x["enterprise_value"]>x["pv_explicit_fcff"]
    assert 0<x["terminal_value_pct_ev"]<1
def test_invalid_dcf():
    with pytest.raises(ValueError): dcf_valuation([100],.05,.05)
def test_fcff():
    x=project_fcff(1000,[.1,.1],[.2,.22],.02,.05,.1,.2)
    assert len(x)==2 and x.fcff.iloc[0]>0
def test_multiples():
    assert implied_ev(100,10)==1000
    assert valuation_range(100,8,12)==(800,1200)
def test_offer():
    assert offer_price(100,.2)==pytest.approx(120)
    assert purchase_equity_value(120,10)==1200
