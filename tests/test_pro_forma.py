from ma_valuation.model import run_model


def test_integrated_combined_pro_forma_balances():
    model = run_model()
    pf = model["combined_pro_forma"]
    assert abs(pf["balance_sheet_check"]) < 1e-5
    assert pf["total_assets"] > 0
    assert pf["total_liabilities"] > 0
    assert pf["total_equity"] > 0
    assert pf["acquirer_period"] == "2026-10-31"
    assert pf["target_period"] == "2026-09-30"


def test_merger_sources_and_uses_balance():
    model = run_model()
    assert abs(model["merger"]["sources_uses_check"]) < 1e-6
