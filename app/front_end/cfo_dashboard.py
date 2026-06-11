import streamlit as st
import pandas as pd
from services.machines_service import machines_service
from services.ofi_engine import ofi_engine
from services.cfo_agent import cfo_agent
from utils.logger_config import get_logger

logger = get_logger(__name__)

def show_cfo_dashboard():
    logger.info("CFO Dashboard page started")
    
    st.markdown("<h1 class='main-header'>CFO Dashboard: Financial Exposure</h1>", unsafe_allow_html=True)
    st.markdown("<p class='sub-header'>Real-time financial risk analysis based on operational telemetry.</p>", unsafe_allow_html=True)

    # Get all machines
    try:
        response = machines_service.get_machines()
        machines = response.get('machines', [])
    except Exception as e:
        logger.error(f"Failed to load machines: {e}")
        st.error("Could not load machine data.")
        return

    # Calculate Enterprise Financial Risk
    total_revenue_risk = 0
    total_margin_risk = 0
    total_ebitda_risk = 0
    
    machine_exposures = []

    for m in machines:
        oee_data = ofi_engine.get_machine_oee(m['machine_id'], m)
        metrics = ofi_engine.calculate_financial_metrics(m['machine_id'], oee_data)
        
        # We only care about risk (Lost Units -> EBITDA Impact)
        rev_risk = metrics['revenue_loss']
        margin_risk = metrics['margin_loss']
        ebitda_risk = metrics['ebitda_impact']
        
        total_revenue_risk += rev_risk
        total_margin_risk += margin_risk
        total_ebitda_risk += ebitda_risk
        
        machine_exposures.append({
            "Machine": m['machine_id'],
            "Status": m['status'],
            "Revenue Risk": f"₹{rev_risk:,.2f}",
            "Margin Risk": f"₹{margin_risk:,.2f}",
            "EBITDA Risk": f"₹{ebitda_risk:,.2f}",
            "_ebitda_raw": ebitda_risk
        })

    # Executive Summary Generation
    st.markdown("### Executive Intelligence")
    if st.button("🤖 Generate Executive Summary"):
        with st.spinner("Gemini is analyzing the enterprise financial risk..."):
            context = f"Enterprise total EBITDA risk is {total_ebitda_risk}. The machine exposures are: {machine_exposures}"
            summary = cfo_agent.get_executive_summary(context)
            st.info(summary)
            
    st.markdown("---")

    # Display Top Metrics
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"<div class='metric-card highlight-metric'>", unsafe_allow_html=True)
        st.markdown(f"<h3>Revenue at Risk</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2>₹{total_revenue_risk:,.2f}</h2>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown(f"<div class='metric-card highlight-metric'>", unsafe_allow_html=True)
        st.markdown(f"<h3>Margin at Risk</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2>₹{total_margin_risk:,.2f}</h2>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col3:
        st.markdown(f"<div class='metric-card alert-metric'>", unsafe_allow_html=True)
        st.markdown(f"<h3>EBITDA at Risk</h3>", unsafe_allow_html=True)
        st.markdown(f"<h2>₹{total_ebitda_risk:,.2f}</h2>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # Display Machine-wise exposure sorted by risk
    st.markdown("### Top Financial Loss Drivers (Machine-wise Exposure)")
    
    machine_exposures.sort(key=lambda x: x['_ebitda_raw'], reverse=True)
    
    if machine_exposures:
        st.dataframe(
            [{k: v for k, v in m.items() if k != '_ebitda_raw'} for m in machine_exposures],
            width="stretch" # Fixed from use_container_width deprecation warning
        )
    else:
        st.info("No financial exposure detected.")

