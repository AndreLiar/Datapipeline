"""
Main Streamlit application for Data Pipeline Agents.
"""

import streamlit as st
import traceback

from .components import create_sidebar, ChatHistory, AgentInterface
from .pages import show_home_page
from .utils import get_cached_agents


def create_app():
    """Create and configure the Streamlit app."""
    # Page configuration
    st.set_page_config(
        page_title="Data Pipeline Agents",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    ChatHistory.initialize_session_state()
    
    # Main app
    main()


def main():
    """Main application logic."""
    st.title("🤖 Data Pipeline Agents")
    st.markdown("---")
    
    # Create sidebar and get selected page
    page = create_sidebar()
    
    # Handle navigation targets from other pages
    if hasattr(st.session_state, 'nav_target'):
        page = st.session_state.nav_target
        delattr(st.session_state, 'nav_target')
    
    # Load agents
    agents = get_cached_agents()
    if agents is None:
        st.error("❌ Unable to load agents. Please check the system configuration.")
        return
    
    # Route to appropriate page
    try:
        if page == "🏠 Home":
            show_home_page()
        elif page == "📊 Data Analyst":
            AgentInterface.show_agent_page("Data Analyst", agents['data_analyst'])
        elif page == "🔧 Data Engineer":
            AgentInterface.show_agent_page("Data Engineer", agents['data_engineer'])
        elif page == "🧪 Data Scientist":
            AgentInterface.show_agent_page("Data Scientist", agents['data_scientist'])
        elif page == "🤝 Collaborative":
            AgentInterface.show_collaborative_interface()
        elif page == "📈 Chat History":
            ChatHistory.show_history()
        else:
            st.error(f"Unknown page: {page}")
    
    except Exception as e:
        st.error(f"❌ Error loading page: {str(e)}")
        
        with st.expander("🔍 Error Details"):
            st.error(f"📋 Traceback: {traceback.format_exc()}")
    
    # Show recent chats in sidebar
    ChatHistory.show_recent_sidebar()


if __name__ == "__main__":
    create_app()