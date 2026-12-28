"""CAPM-based WACC calculations."""
def calculate_wacc(risk_free_rate,equity_risk_premium,beta,pre_tax_cost_of_debt,tax_rate,debt_weight):
    if not 0<=risk_free_rate<=1 or not 0<=equity_risk_premium<=1 or beta<0 or not 0<=tax_rate<1 or not 0<=debt_weight<=1: raise ValueError("Invalid WACC input.")
    coe=risk_free_rate+beta*equity_risk_premium; at_cod=pre_tax_cost_of_debt*(1-tax_rate)
    return {"cost_of_equity":coe,"after_tax_cost_of_debt":at_cod,"equity_weight":1-debt_weight,"debt_weight":debt_weight,"wacc":(1-debt_weight)*coe+debt_weight*at_cod}
