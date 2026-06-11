import streamlit as st
from services.machines_service import machines_service
from services.recommendation_engine import generate_recommendations
from services.oee_service import calculate_mock_oee
from utils.logger_config import get_logger

logger = get_logger(__name__)

def show_executive_dashboard():
    """Renders the Executive High-Level Dashboard."""
    logger.info("Executive Dashboard page started")
    
    st.markdown("<h2 style='text-align: center;'>Executive Operations Dashboard</h2>", unsafe_allow_html=True)
    
    # Fetch machines
    machines_data = machines_service.get_machines()
    machines = machines_data.get('machines', [])
    
    # Enterprise OEE Calculation (Average of all mock OEEs)
    total_oee = 0
    valid_machines = 0
    for m in machines:
        sensor_data = {'vibration': m['vibration'], 'temperature': m['temperature']}
        oee = calculate_mock_oee(m['machine_id'], sensor_data)['oee']
        total_oee += oee
        valid_machines += 1
        
    enterprise_oee = round(total_oee / valid_machines, 2) if valid_machines > 0 else 0
    
    # Get Recommendations
    recs = generate_recommendations(machines)
    
    total_ebitda_risk = sum(r['ebitda_exposure'] for r in recs)
    
    # Top Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Enterprise OEE", f"{enterprise_oee}%")
    col2.metric("Total EBITDA at Risk", f"₹{total_ebitda_risk/100000:.2f} Lakh", delta="Immediate Action Required", delta_color="inverse")
    col3.metric("Critical Machines", f"{len([r for r in recs if r['status'] == 'High'])}")
    
    st.markdown("---")
    
    st.subheader("Recommended Actions")
    if recs:
        for r in recs:
            with st.expander(f"Priority #{r['priority']}: Machine {r['machine_id']} (ROI: {r['roi']}x)", expanded=(r['priority']==1)):
                st.write(f"**Failure Risk:** {r['failure_risk']}%")
                st.write(f"**Estimated EBITDA Exposure:** ₹{r['ebitda_exposure']/100000:.2f} Lakh")
                st.write(f"**Estimated Repair Cost:** ₹{r['repair_cost']/100000:.2f} Lakh")
                st.info(f"Executing this repair immediately will protect ₹{r['ebitda_exposure']/100000:.2f}L of EBITDA for a cost of ₹{r['repair_cost']/100000:.2f}L.")
    else:
        st.success("No recommended actions at this time. Operations are running smoothly.")
