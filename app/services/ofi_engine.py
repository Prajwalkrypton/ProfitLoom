def calculate_financial_impact(downtime_hours, production_rate, selling_price, variable_cost):
    """
    Operational-to-Financial Intelligence Engine (OFI Engine).
    Translates operational losses (downtime) into exact financial impacts.
    """
    # 1. Production Loss
    lost_units = downtime_hours * production_rate
    
    # 2. Revenue Loss
    revenue_loss = lost_units * selling_price
    
    # 3. Contribution Margin Loss
    contribution_margin_per_unit = selling_price - variable_cost
    margin_loss = lost_units * contribution_margin_per_unit
    
    # 4. EBITDA Impact (assuming fixed costs don't change, margin loss falls straight to EBITDA)
    ebitda_impact = margin_loss
    
    return {
        "downtime_hours": downtime_hours,
        "lost_units": round(lost_units, 2),
        "revenue_loss": round(revenue_loss, 2),
        "margin_loss": round(margin_loss, 2),
        "ebitda_impact": round(ebitda_impact, 2)
    }

def generate_ofi_report(machine_id, event, downtime_hours, production_rate=150, selling_price=5000, variable_cost=3000):
    """
    Generates the complete causal tracking chain for the CFO Dashboard.
    """
    impacts = calculate_financial_impact(downtime_hours, production_rate, selling_price, variable_cost)
    
    chain = f"""
Machine {machine_id}
↓
{event}
↓
{downtime_hours} Hours Downtime
↓
{impacts['lost_units']} Units Lost
↓
₹{impacts['revenue_loss'] / 100000:.2f} Lakh Revenue Loss
↓
₹{impacts['margin_loss'] / 100000:.2f} Lakh Margin Loss
↓
₹{impacts['ebitda_impact'] / 100000:.2f} Lakh EBITDA Impact
    """
    return chain.strip()
