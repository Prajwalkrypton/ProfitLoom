"""
Header Component for ProfitLoom

This component creates the main header and navigation.
"""

import streamlit as st
import base64
import os
import sys

# Import centralized configuration
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.front_end_config import frontend_config
from utils.css_styles import get_common_styles

def create_header():
    """
    Creates the main header component with ProfitLoom branding.
    
    Returns:
        None: Renders the header directly to the Streamlit app
    """
    try:
        # Load common CSS styles
        st.markdown(get_common_styles(), unsafe_allow_html=True)
        
        # Enhanced Header with ProfitLoom Logo and Navigation
        current_page = st.session_state.get('current_page', 'dashboard')
        # Handle active states
        active_dashboard = current_page == 'dashboard'
        active_machines = current_page == 'machines' or current_page == 'machine_details'
        active_cfo = current_page == 'cfo_dashboard'
        active_exec = current_page == 'executive_dashboard'
        active_graph = current_page == 'graph_explorer'
        
        st.markdown(f"""
        <div class="header-container">
            <div class="header-left">
                <span class="header-title">ProfitLoom</span>
            </div>
            <div class="header-right">
                <div class="header-navigation">
                    <a href="?page=dashboard" target="_self" class="nav-link {'active' if active_dashboard else ''}">
                        Home
                    </a>
                    <a href="?page=executive_dashboard" target="_self" class="nav-link {'active' if active_exec else ''}">
                        Executive
                    </a>
                    <a href="?page=cfo_dashboard" target="_self" class="nav-link {'active' if active_cfo else ''}">
                        CFO
                    </a>
                    <a href="?page=graph_explorer" target="_self" class="nav-link {'active' if active_graph else ''}">
                        Knowledge Graph
                    </a>
                    <a href="?page=machines" target="_self" class="nav-link {'active' if active_machines else ''}">
                        Machines
                    </a>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Handle page navigation from URL parameters
        if 'page' in st.query_params:
            page = st.query_params['page']
            valid_pages = ['dashboard', 'machines', 'machine_details', 'cfo_dashboard', 'executive_dashboard', 'graph_explorer']
            if page in valid_pages and st.session_state.get('current_page') != page:
                st.session_state.current_page = page
                # Handle machine details page with machine_id parameter
                if page == 'machine_details' and 'machine_id' in st.query_params:
                    st.session_state.selected_machine = st.query_params['machine_id']
                st.rerun()
        
    except Exception as e:
        # Fallback header
        current_page = st.session_state.get('current_page', 'dashboard')
        # Handle active states
        active_dashboard = current_page == 'dashboard'
        active_machines = current_page == 'machines' or current_page == 'machine_details'
        active_cfo = current_page == 'cfo_dashboard'
        active_exec = current_page == 'executive_dashboard'
        active_graph = current_page == 'graph_explorer'
        
        st.markdown(f"""
        <div class="header-container">
            <div class="header-left">
                <span class="header-title">ProfitLoom</span>
            </div>
            <div class="header-right">
                <div class="header-navigation">
                    <a href="?page=dashboard" target="_self" class="nav-link {'active' if active_dashboard else ''}">
                        Home
                    </a>
                    <a href="?page=executive_dashboard" target="_self" class="nav-link {'active' if active_exec else ''}">
                        Executive
                    </a>
                    <a href="?page=cfo_dashboard" target="_self" class="nav-link {'active' if active_cfo else ''}">
                        CFO
                    </a>
                    <a href="?page=graph_explorer" target="_self" class="nav-link {'active' if active_graph else ''}">
                        Knowledge Graph
                    </a>
                    <a href="?page=machines" target="_self" class="nav-link {'active' if active_machines else ''}">
                        Machines
                    </a>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if 'page' in st.query_params:
            page = st.query_params['page']
            valid_pages = ['dashboard', 'machines', 'machine_details', 'cfo_dashboard', 'executive_dashboard', 'graph_explorer']
            if page in valid_pages and st.session_state.get('current_page') != page:
                st.session_state.current_page = page
                # Handle machine details page with machine_id parameter
                if page == 'machine_details' and 'machine_id' in st.query_params:
                    st.session_state.selected_machine = st.query_params['machine_id']
                st.rerun()
