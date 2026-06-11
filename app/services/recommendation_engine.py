from services.ofi_engine import calculate_financial_impact

def generate_recommendations(machines):
    """
    Action Recommendation Engine: Evaluates machines and prioritizes maintenance based on financial ROI.
    """
    recommendations = []
    
    for machine in machines:
        if machine['status'] in ["High", "Medium"]:
            # Predict downtime based on risk
            predicted_downtime = 4.5 if machine['status'] == "High" else 1.2
            
            # Calculate financial exposure
            financials = calculate_financial_impact(
                downtime_hours=predicted_downtime,
                production_rate=150,
                selling_price=5000,
                variable_cost=3000
            )
            
            ebitda_exposure = financials['ebitda_impact']
            
            # Mock repair costs
            repair_cost = 60000 if machine['status'] == "High" else 25000
            
            # Calculate ROI (Avoid division by zero)
            roi = round(ebitda_exposure / repair_cost, 1) if repair_cost > 0 else 0
            
            recommendations.append({
                "machine_id": machine['machine_id'],
                "status": machine['status'],
                "failure_risk": 84 if machine['status'] == "High" else 45, # Mock risk %
                "ebitda_exposure": ebitda_exposure,
                "repair_cost": repair_cost,
                "roi": roi
            })
            
    # Sort by highest ROI
    recommendations = sorted(recommendations, key=lambda x: x['roi'], reverse=True)
    
    # Add priority ranking
    for i, rec in enumerate(recommendations):
        rec['priority'] = i + 1
        
    return recommendations
