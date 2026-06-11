def simulate_oee_improvement(current_oee, target_oee, total_available_hours, production_rate, selling_price, variable_cost):
    """
    Scenario Engine: Simulates the financial impact of improving OEE.
    """
    # Current state
    current_productive_hours = total_available_hours * (current_oee / 100.0)
    current_units = current_productive_hours * production_rate
    current_revenue = current_units * selling_price
    current_margin = current_units * (selling_price - variable_cost)
    
    # Target state
    target_productive_hours = total_available_hours * (target_oee / 100.0)
    target_units = target_productive_hours * production_rate
    target_revenue = target_units * selling_price
    target_margin = target_units * (selling_price - variable_cost)
    
    # Impact
    revenue_impact = target_revenue - current_revenue
    margin_impact = target_margin - current_margin
    
    return {
        "current_oee": current_oee,
        "target_oee": target_oee,
        "revenue_impact": round(revenue_impact, 2),
        "margin_impact": round(margin_impact, 2)
    }
