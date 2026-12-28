"""Trading and precedent valuation tools."""
def implied_ev(metric,multiple):
    if metric<0 or multiple<=0: raise ValueError("Metric must be non-negative and multiple positive.")
    return metric*multiple
def valuation_range(metric,low_multiple,high_multiple):
    if low_multiple>high_multiple: raise ValueError("Low multiple exceeds high multiple.")
    return implied_ev(metric,low_multiple),implied_ev(metric,high_multiple)
