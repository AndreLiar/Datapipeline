"""
Sidebar navigation component.
"""

import streamlit as st


def create_sidebar() -> str:
    """
    Create sidebar navigation and return selected page.
    
    Returns:
        Selected page name
    """
    st.sidebar.title("🧭 Navigation")
    
    page = st.sidebar.selectbox(
        "Choose a page:",
        [
            "🏠 Home", 
            "📊 Data Analyst", 
            "🔧 Data Engineer", 
            "🧪 Data Scientist", 
            "🤝 Collaborative", 
            "📈 Chat History"
        ]
    )
    
    # Agent status indicators
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🤖 Agent Status")
    
    # You could add agent health checks here
    st.sidebar.markdown("✅ Data Analyst: Ready")
    st.sidebar.markdown("✅ Data Engineer: Ready") 
    st.sidebar.markdown("✅ Data Scientist: Ready")
    
    # Quick stats
    if hasattr(st.session_state, 'chat_history') and st.session_state.chat_history:
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 📊 Session Stats")
        st.sidebar.metric("Total Queries", len(st.session_state.chat_history))
        
        agents_used = set(chat['agent'] for chat in st.session_state.chat_history)
        st.sidebar.metric("Agents Used", len(agents_used))
    
    return page