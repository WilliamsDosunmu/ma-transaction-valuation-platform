"""Trading comparables and precedent transaction calculations."""
def implied_ev(ebitda,multiple):
    if ebitda<0 or multiple<=0: raise ValueError("EBITDA must be non-negative and multiple positive.")
    return ebitda*multiple
def valuation_range(ebitda,low_multiple,high_multiple):
    if low_multiple>high_multiple: raise ValueError("Low multiple cannot exceed high multiple.")
    return implied_ev(ebitda,low_multiple),implied_ev(ebitda,high_multiple)
