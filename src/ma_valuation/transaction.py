"""Offer mechanics and simplified accretion/dilution."""
def offer_price(share_price,premium):
    if share_price<=0 or premium<0: raise ValueError("Invalid share price or premium.")
    return share_price*(1+premium)
def purchase_equity_value(offer,shares_m):
    if offer<=0 or shares_m<=0: raise ValueError("Offer price and shares must be positive.")
    return offer*shares_m
def accretion_dilution(acquirer_net_income,acquirer_shares_m,target_net_income,purchase_equity_value,cash_pct,debt_rate,tax_rate,synergies,integration_cost=0):
    if acquirer_shares_m<=0 or purchase_equity_value<=0 or not 0<=cash_pct<=1 or not 0<=tax_rate<1: raise ValueError("Invalid transaction assumptions.")
    debt=purchase_equity_value*(1-cash_pct); interest=debt*debt_rate*(1-tax_rate)
    incremental=target_net_income+(synergies-integration_cost)*(1-tax_rate)-interest
    eps=acquirer_net_income/acquirer_shares_m; pro=(acquirer_net_income+incremental)/acquirer_shares_m
    return {"standalone_eps":eps,"pro_forma_eps":pro,"eps_change":pro-eps,"accretion_dilution_pct":(pro/eps-1)*100,"debt_funding":debt,"after_tax_interest":interest}
