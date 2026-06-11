import streamlit as st
from services.cfo_agent import generate_copilot_response
import logging

logger = logging.getLogger(__name__)

def render_copilot_sidebar():
    """Renders the persistent CFO Copilot sidebar."""
    with st.sidebar:
        st.markdown("### 🤖 Ask ProfitLoom")
        st.markdown("*Your Explainable Financial Advisor*")
        
        # Initialize chat history if not exists
        if "messages" not in st.session_state:
            st.session_state.messages = []
            
        # Display chat messages from history
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # Quick Suggested Questions (only show if no history)
        if not st.session_state.messages:
            st.markdown("**Suggested Questions:**")
            suggestions = [
                "Why is EBITDA currently at risk?",
                "Which machine has the highest financial exposure?",
                "What action delivers the highest ROI?",
                "Summarize today's operational risks."
            ]
            for q in suggestions:
                if st.button(q, key=f"btn_{q}"):
                    # User asked a suggested question
                    st.session_state.messages.append({"role": "user", "content": q})
                    
                    # Rerun to show the user message immediately, 
                    # then handle the assistant response.
                    st.rerun()

        # Handle User Input
        if prompt := st.chat_input("Ask about financial risks..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
                
            # Assistant Response
            with st.chat_message("assistant"):
                with st.spinner("Analyzing causal chain..."):
                    current_page = st.session_state.get('current_page', 'dashboard')
                    selected_machine = st.session_state.get('selected_machine', None)
                    
                    response = generate_copilot_response(
                        query=prompt, 
                        current_page=current_page, 
                        machine_id=selected_machine
                    )
                    st.markdown(response)
                    
            st.session_state.messages.append({"role": "assistant", "content": response})
