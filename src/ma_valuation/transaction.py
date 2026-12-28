"""Offer mechanics and simplified merger consequences."""
def offer_price(share_price,premium):
    if share_price<=0 or premium<0: raise ValueError("Invalid offer assumptions.")
    return share_price*(1+premium)
def purchase_equity_value(offer,shares):
    if offer<=0 or shares<=0: raise ValueError("Offer and shares must be positive.")
    return offer*shares
def accretion_dilution(acquirer_net_income,acquirer_shares,target_net_income,purchase_equity_value,cash_pct,debt_pct,stock_pct,acquirer_share_price,debt_rate,tax_rate,synergies,integration_cost=0,incremental_amortisation=0):
    if abs(cash_pct+debt_pct+stock_pct-1)>1e-6: raise ValueError("Funding percentages must total 100%.")
    if acquirer_shares<=0 or acquirer_share_price<=0 or purchase_equity_value<=0: raise ValueError("Invalid purchase/acquirer inputs.")
    debt=purchase_equity_value*debt_pct; stock=purchase_equity_value*stock_pct; new_shares=stock/acquirer_share_price; interest=debt*debt_rate*(1-tax_rate)
    incremental=target_net_income+(synergies-integration_cost-incremental_amortisation)*(1-tax_rate)-interest
    eps=acquirer_net_income/acquirer_shares; pro=(acquirer_net_income+incremental)/(acquirer_shares+new_shares)
    return {"standalone_eps":eps,"pro_forma_eps":pro,"eps_change":pro-eps,"accretion_dilution_pct":(pro/eps-1)*100,"debt_funding":debt,"stock_funding":stock,"new_shares_m":new_shares,"after_tax_interest":interest,"incremental_earnings":incremental}
