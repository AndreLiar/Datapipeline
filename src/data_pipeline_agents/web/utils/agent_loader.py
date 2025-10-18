"""
Agent loading utilities for the web interface.
"""

import sys
import os
from typing import Dict, Tuple, Any, Callable

import streamlit as st


def load_agents() -> Tuple[bool, Dict[str, Callable]]:
    """
    Load all agents with proper error handling.
    
    Returns:
        Tuple of (success, agents_dict_or_error_message)
    """
    try:
        # Import from the new modular structure
        from ...agents import AgentRegistry
        
        # Initialize the registry
        agents = {
            'data_analyst': lambda: AgentRegistry.get_agent("DataAnalyst"),
            'data_engineer': lambda: AgentRegistry.get_agent("DataEngineer"), 
            'data_scientist': lambda: AgentRegistry.get_agent("DataScientist")
        }
        
        # Test that agents can be created
        for agent_name, agent_creator in agents.items():
            try:
                agent = agent_creator()
                if agent is None:
                    return False, f"Agent {agent_name} could not be created"
            except Exception as e:
                return False, f"Error creating {agent_name}: {str(e)}"
        
        return True, agents
        
    except ImportError as e:
        # Fallback to legacy imports if new structure not available
        return _load_legacy_agents()
    except Exception as e:
        return False, f"Unexpected error loading agents: {str(e)}"


def _load_legacy_agents() -> Tuple[bool, Dict[str, Callable]]:
    """
    Fallback loader for legacy agent structure.
    
    Returns:
        Tuple of (success, agents_dict_or_error_message)  
    """
    try:
        # Add current directory to path for legacy imports
        current_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
        if current_dir not in sys.path:
            sys.path.insert(0, current_dir)
        
        from data_analyst_agent import create_data_analyst_agent
        from data_engineer_agent import create_data_engineer_agent
        from data_scientist_agent import create_data_scientist_agent
        
        return True, {
            'data_analyst': create_data_analyst_agent,
            'data_engineer': create_data_engineer_agent,
            'data_scientist': create_data_scientist_agent
        }
    except Exception as e:
        return False, f"Error loading legacy agents: {str(e)}"


@st.cache_resource
def get_cached_agents():
    """
    Get agents with caching for better performance.
    
    Returns:
        Cached agent creators
    """
    success, agents_or_error = load_agents()
    
    if not success:
        st.error(f"❌ Failed to load agents: {agents_or_error}")
        return None
    
    return agents_or_error


def show_agent_status():
    """Display agent loading status in the interface."""
    agents = get_cached_agents()
    
    if agents is None:
        st.error("❌ Agents could not be loaded")
        st.info("💡 Please check your Python environment and dependencies.")
        return False
    
    # Optional: Show detailed status
    with st.expander("🔍 Agent Status Details"):
        for agent_name, agent_creator in agents.items():
            try:
                agent = agent_creator()
                if agent:
                    st.success(f"✅ {agent_name.replace('_', ' ').title()}: Ready")
                else:
                    st.warning(f"⚠️ {agent_name.replace('_', ' ').title()}: Not available")
            except Exception as e:
                st.error(f"❌ {agent_name.replace('_', ' ').title()}: Error - {str(e)}")
    
    return True