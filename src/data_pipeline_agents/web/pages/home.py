"""
Home page for the Data Pipeline Agents web interface.
"""

import streamlit as st


def show_home_page():
    """Display the home page with overview and quick start guide."""
    st.markdown("## Welcome to Data Pipeline Agents")
    
    # Overview cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        ### 📊 Data Analyst
        - Execute SQL queries
        - Create visualizations  
        - Data exploration
        - Business insights
        - Statistical analysis
        """)
        
        if st.button("🚀 Go to Data Analyst", key="goto_analyst"):
            st.session_state.nav_target = "📊 Data Analyst"
            st.rerun()
    
    with col2:
        st.markdown("""
        ### 🔧 Data Engineer
        - Data quality assessment
        - ETL pipelines
        - Data transformations
        - Performance optimization
        - Monitoring & backups
        """)
        
        if st.button("🚀 Go to Data Engineer", key="goto_engineer"):
            st.session_state.nav_target = "🔧 Data Engineer"
            st.rerun()
    
    with col3:
        st.markdown("""
        ### 🧪 Data Scientist
        - Machine learning models
        - Statistical analysis
        - Clustering analysis
        - Interactive dashboards
        - Predictive analytics
        """)
        
        if st.button("🚀 Go to Data Scientist", key="goto_scientist"):
            st.session_state.nav_target = "🧪 Data Scientist"
            st.rerun()
    
    # Collaborative workflow section
    st.markdown("---")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        ### 🤝 Collaborative Workflow
        For complex tasks that require multiple types of expertise, use our collaborative workflow.
        Agents can automatically delegate tasks to each other based on the requirements.
        """)
    
    with col2:
        if st.button("🤝 Try Collaborative Mode", type="primary"):
            st.session_state.nav_target = "🤝 Collaborative"
            st.rerun()
    
    # Quick start guide
    st.markdown("---")
    st.markdown("### 🚀 Quick Start Guide")
    
    with st.expander("📖 How to Use", expanded=True):
        st.markdown("""
        1. **Choose an Agent**: Select from Data Analyst, Data Engineer, or Data Scientist
        2. **Enter Your Query**: Type your question or request in the text area
        3. **Execute**: Click the execute button to get your response
        4. **View History**: Check the Chat History page to see all previous interactions
        5. **Try Collaborative**: For complex tasks, use collaborative mode
        """)
    
    # Feature highlights
    st.markdown("### ✨ Key Features")
    
    features_col1, features_col2 = st.columns(2)
    
    with features_col1:
        st.markdown("""
        **🎯 Specialized Agents**
        - Each agent has domain-specific tools
        - Optimized for different data tasks
        - Advanced capabilities in their expertise
        
        **🔄 Intelligent Routing**
        - Automatic query routing
        - Context-aware responses
        - Multi-step workflows
        """)
    
    with features_col2:
        st.markdown("""
        **📊 Rich Visualizations**
        - Interactive charts and graphs
        - Statistical analysis outputs
        - Dashboard generation
        
        **💾 Data Management**
        - Quality assessment tools
        - Backup and monitoring
        - Performance optimization
        """)
    
    # System status
    st.markdown("---")
    st.markdown("### 🏥 System Status")
    
    status_col1, status_col2, status_col3 = st.columns(3)
    
    with status_col1:
        st.success("✅ Data Analyst: Online")
    
    with status_col2:
        st.success("✅ Data Engineer: Online")
    
    with status_col3:
        st.success("✅ Data Scientist: Online")
    
    # Recent activity (if any)
    if hasattr(st.session_state, 'chat_history') and st.session_state.chat_history:
        st.markdown("---")
        st.markdown("### 📈 Recent Activity")
        
        recent_chats = list(reversed(st.session_state.chat_history))[:3]
        
        for chat in recent_chats:
            with st.expander(f"🤖 {chat['agent']} - {chat['timestamp']}"):
                st.write(f"**Query:** {chat['query']}")
                if len(chat['response']) > 200:
                    st.write(f"**Response:** {chat['response'][:200]}...")
                else:
                    st.write(f"**Response:** {chat['response']}")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🤖 Data Pipeline Agents | Powered by LangChain & LangGraph</p>
    </div>
    """, unsafe_allow_html=True)