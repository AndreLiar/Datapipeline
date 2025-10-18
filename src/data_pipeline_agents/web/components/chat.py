"""
Chat history component.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
from typing import List, Dict, Any


class ChatHistory:
    """Manages chat history display and operations."""
    
    @staticmethod
    def initialize_session_state():
        """Initialize chat history in session state."""
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
    
    @staticmethod
    def add_to_history(agent: str, query: str, response: str):
        """Add a new chat entry to history."""
        ChatHistory.initialize_session_state()
        
        st.session_state.chat_history.append({
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'agent': agent,
            'query': query,
            'response': response
        })
    
    @staticmethod
    def show_history():
        """Display the complete chat history page."""
        st.markdown("## 📈 Chat History")
        
        ChatHistory.initialize_session_state()
        
        if not st.session_state.chat_history:
            st.info("No chat history yet. Start using the agents to see your conversation history here!")
            return
        
        # Summary stats
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Queries", len(st.session_state.chat_history))
        
        with col2:
            agents_used = set(chat['agent'] for chat in st.session_state.chat_history)
            st.metric("Agents Used", len(agents_used))
        
        with col3:
            if st.button("🧹 Clear History"):
                st.session_state.chat_history = []
                st.rerun()
        
        # Filter options
        st.markdown("### 🔍 Filter Options")
        col1, col2 = st.columns(2)
        
        with col1:
            all_agents = sorted(set(chat['agent'] for chat in st.session_state.chat_history))
            selected_agents = st.multiselect(
                "Filter by Agent:",
                all_agents,
                default=all_agents
            )
        
        with col2:
            show_latest = st.number_input(
                "Show latest N entries:",
                min_value=1,
                max_value=len(st.session_state.chat_history),
                value=min(10, len(st.session_state.chat_history))
            )
        
        # Filter and display history
        filtered_history = [
            chat for chat in st.session_state.chat_history 
            if chat['agent'] in selected_agents
        ]
        
        # Show latest entries
        recent_history = list(reversed(filtered_history))[:show_latest]
        
        st.markdown("### 📝 Recent Conversations")
        
        for i, chat in enumerate(recent_history):
            with st.expander(f"🤖 {chat['agent']} - {chat['timestamp']}"):
                st.markdown(f"**Query:** {chat['query']}")
                st.markdown(f"**Response:** {chat['response']}")
        
        # Export option
        if st.button("📤 Export Chat History"):
            ChatHistory._export_history()
    
    @staticmethod
    def _export_history():
        """Export chat history to CSV."""
        if not st.session_state.chat_history:
            st.warning("No chat history to export.")
            return
        
        df = pd.DataFrame(st.session_state.chat_history)
        csv = df.to_csv(index=False)
        
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
    
    @staticmethod
    def show_recent_sidebar(limit: int = 3):
        """Show recent chat entries in sidebar."""
        ChatHistory.initialize_session_state()
        
        if not st.session_state.chat_history:
            return
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 💬 Recent Chats")
        
        recent = list(reversed(st.session_state.chat_history))[:limit]
        
        for chat in recent:
            with st.sidebar.expander(f"{chat['agent'][:8]}... - {chat['timestamp'][-8:]}"):
                st.write(f"**Q:** {chat['query'][:50]}...")
                st.write(f"**A:** {chat['response'][:50]}...")