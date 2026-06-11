import streamlit as st
from streamlit_agraph import agraph, Node, Edge, Config
from services.graph_service import graph_service
from services.machines_service import machines_service
from utils.logger_config import get_logger

logger = get_logger(__name__)

def show_graph_explorer():
    """Renders the Knowledge Graph Explorer and 'Why?' panel."""
    logger.info("Graph Explorer page started")
    
    st.markdown("<h2 style='text-align: center;'>Knowledge Graph Explorer</h2>", unsafe_allow_html=True)
    
    # Fetch machines for the dropdown
    machines_data = machines_service.get_machines()
    machine_ids = [m['machine_id'] for m in machines_data.get('machines', [])]
    
    if not machine_ids:
        st.error("No machines found.")
        return
        
    selected_machine = st.selectbox("Select Machine to Analyze Causal Chain", machine_ids)
    
    # Fetch Graph Data
    graph_data = graph_service.get_causal_chain(selected_machine)
    
    if not graph_data:
        st.error("Unable to generate graph data for this machine.")
        return
        
    if "context" not in graph_data or graph_data["context"].get("status") == "Optimal":
        st.success(f"Machine {selected_machine} is operating optimally. No critical causal chains to investigate.")
        return
        
    # Layout
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("Causal Chain Visualization")
        
        # Build agraph nodes
        nodes = []
        for n in graph_data['nodes']:
            nodes.append( Node(id=n['id'], 
                               label=n['label'], 
                               title=n['title'], 
                               size=25, 
                               color=n.get('color', '#3182bd')) )
            
        # Build agraph edges
        edges = []
        for e in graph_data['edges']:
            edges.append( Edge(source=e['source'], 
                               label=e['label'], 
                               target=e['target']) )
            
        config = Config(width=700,
                        height=500,
                        directed=True, 
                        physics=True, 
                        hierarchical=False)
                        
        agraph(nodes=nodes, edges=edges, config=config)

    with col2:
        st.subheader("Why?")
        ctx = graph_data['context']
        
        st.markdown(f"""
        **Machine:** {ctx['machine_id']}
        
        **Failure Probability:** {ctx['failure_probability']}%
        
        **Expected Downtime:** {ctx['expected_downtime']} hrs
        
        **Lost Production:** {ctx['lost_production']} units
        
        **Revenue Exposure:** ₹{ctx['revenue_exposure']/100000:.2f}L
        
        **EBITDA Exposure:** ₹{ctx['ebitda_exposure']/100000:.2f}L
        
        ---
        **Recommended Action:**
        {ctx['recommended_action']}
        
        **Estimated Cost:** ₹{ctx['estimated_cost']/100000:.2f}L
        
        **ROI:** {ctx['roi']}x
        """)
