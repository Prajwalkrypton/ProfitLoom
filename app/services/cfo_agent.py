import os
import logging
import google.generativeai as genai
from services.graph_service import graph_service
from services.ofi_engine import calculate_financial_impact
from services.recommendation_engine import generate_recommendations
from services.machines_service import machines_service
from services.oee_service import calculate_mock_oee

logger = logging.getLogger(__name__)

# Try configuring Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

SYSTEM_PROMPT = """
You are ProfitLoom CFO Copilot.

You are a manufacturing financial analyst.

Use only the provided operational, financial, recommendation, and knowledge graph data.

Do not invent values.

Explain operational events in terms of revenue, margin, and EBITDA impact.
Do NOT attempt to perform raw calculations yourself. The underlying engines have already calculated the financial impacts and ROI. Your job is to explain these metrics logically and provide an executive-level summary.
"""

def _get_context(machine_id: str = None) -> str:
    """Builds a contextual snapshot to inject into the prompt."""
    context_lines = []
    
    # 1. Enterprise Level Context
    machines_data = machines_service.get_machines().get('machines', [])
    if not machines_data:
        return "No machine data available."
        
    total_oee = 0
    for m in machines_data:
        total_oee += calculate_mock_oee(m['machine_id'], {'vibration': m['vibration'], 'temperature': m['temperature']})['oee']
    ent_oee = round(total_oee / len(machines_data), 2) if machines_data else 0
    
    recs = generate_recommendations(machines_data)
    total_ebitda_risk = sum(r['ebitda_exposure'] for r in recs)
    
    context_lines.append("=== Enterprise Overview ===")
    context_lines.append(f"Enterprise OEE: {ent_oee}%")
    context_lines.append(f"Total Enterprise EBITDA at Risk: ₹{total_ebitda_risk/100000:.2f}L")
    
    # 2. Machine Level Context
    if machine_id:
        context_lines.append(f"\n=== Context for Machine: {machine_id} ===")
        graph_data = graph_service.get_causal_chain(machine_id)
        if graph_data and 'context' in graph_data:
            ctx = graph_data['context']
            if ctx.get('status') == 'Optimal':
                context_lines.append(f"Machine {machine_id} is running optimally. No critical risks.")
            else:
                context_lines.append(f"Failure Probability: {ctx['failure_probability']}%")
                context_lines.append(f"Expected Downtime: {ctx['expected_downtime']} hrs")
                context_lines.append(f"Lost Production: {ctx['lost_production']} units")
                context_lines.append(f"Revenue Exposure: ₹{ctx['revenue_exposure']/100000:.2f}L")
                context_lines.append(f"EBITDA Exposure: ₹{ctx['ebitda_exposure']/100000:.2f}L")
                context_lines.append(f"Recommended Action: {ctx.get('recommended_action', 'Replace Components')}")
                context_lines.append(f"Estimated Cost: ₹{ctx['estimated_cost']/100000:.2f}L")
                context_lines.append(f"ROI: {ctx['roi']}x")
                
                context_lines.append("\nCausal Chain:")
                chain_labels = [n['title'] for n in graph_data['nodes']]
                context_lines.append(" -> ".join(chain_labels))
                
    return "\n".join(context_lines)

def generate_copilot_response(query: str, current_page: str, machine_id: str = None) -> str:
    """Generates an answer from Gemini using the current context."""
    if not GEMINI_API_KEY:
        return "⚠️ Gemini API Key not found. Please set `GEMINI_API_KEY` in your `.env` file."
        
    try:
        model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=SYSTEM_PROMPT)
        
        context_data = _get_context(machine_id)
        
        full_prompt = f"""
        User Query: {query}
        
        Current App Page: {current_page}
        
        {context_data}
        
        Provide a concise, professional answer. Use markdown.
        """
        
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        logger.error(f"Gemini API Error: {e}")
        return f"Error communicating with Gemini Copilot: {e}"

def generate_executive_summary() -> str:
    """Generates a high-level executive summary across all machines."""
    if not GEMINI_API_KEY:
        return "⚠️ Gemini API Key not found. Please set `GEMINI_API_KEY` in your `.env` file."
        
    try:
        model = genai.GenerativeModel('gemini-1.5-flash', system_instruction=SYSTEM_PROMPT)
        context_data = _get_context(None)
        
        # Add the top risk specifically
        machines_data = machines_service.get_machines().get('machines', [])
        recs = generate_recommendations(machines_data)
        
        if recs:
            top_rec = recs[0]
            context_data += f"\n\nTop Priority Machine: {top_rec['machine_id']}"
            context_data += f"\nRecommended Action ROI: {top_rec['roi']}x"
            context_data += f"\nEBITDA to Protect: ₹{top_rec['ebitda_exposure']/100000:.2f}L"
            
        full_prompt = f"""
        {context_data}
        
        Generate an Executive Summary for today. 
        Format exactly like this example, using the data above:
        
        Today's ProfitLoom Executive Summary

        Enterprise OEE: X%

        Top Risk:
        Machine Y

        Expected EBITDA Exposure:
        Z

        Recommended Action:
        [Action]

        Estimated Cost:
        [Cost]

        Expected ROI:
        [ROI]x
        """
        
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        logger.error(f"Gemini API Error: {e}")
        return f"Error generating summary: {e}"
