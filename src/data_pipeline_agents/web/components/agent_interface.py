"""
Agent interface component for interacting with individual agents.
"""

import streamlit as st
import traceback
from typing import Dict, List, Callable, Any

from .chat import ChatHistory


class AgentInterface:
    """Interface for interacting with agents."""
    
    # Example queries for different agent types
    EXAMPLE_QUERIES = {
        "Data Analyst": [
            "Show me the top 10 customers by total order value",
            "Create a bar chart of sales by country", 
            "What are the most popular products?",
            "Analyze customer order patterns"
        ],
        "Data Engineer": [
            "Assess data quality of the customer table",
            "Create a backup of the orders table",
            "Optimize performance for the customer table",
            "Monitor data changes in orders table"
        ],
        "Data Scientist": [
            "Perform exploratory data analysis on orders",
            "Build a customer segmentation model",
            "Create an interactive dashboard for sales data",
            "Train a purchase prediction model"
        ]
    }
    
    @staticmethod
    def show_agent_page(agent_name: str, agent_creator: Callable):
        """
        Display the agent interaction page.
        
        Args:
            agent_name: Name of the agent
            agent_creator: Function to create the agent instance
        """
        st.markdown(f"## 🤖 {agent_name}")
        
        # Show examples
        AgentInterface._show_examples(agent_name)
        
        # Query input interface
        AgentInterface._show_query_interface(agent_name, agent_creator)
    
    @staticmethod
    def _show_examples(agent_name: str):
        """Show example queries for the agent."""
        examples = AgentInterface.EXAMPLE_QUERIES.get(agent_name, [])
        
        if not examples:
            return
        
        with st.expander("💡 Example Queries"):
            for i, example in enumerate(examples):
                if st.button(f"📝 {example}", key=f"example_{agent_name}_{i}"):
                    st.session_state.current_query = example
    
    @staticmethod
    def _show_query_interface(agent_name: str, agent_creator: Callable):
        """Show the query input interface."""
        # Query input
        query = st.text_area(
            f"Ask the {agent_name}:",
            value=st.session_state.get('current_query', ''),
            height=100,
            key=f"query_input_{agent_name}",
            placeholder=f"Enter your question for the {agent_name}..."
        )
        
        col1, col2, col3 = st.columns([1, 1, 3])
        
        with col1:
            if st.button(f"🚀 Execute", type="primary", key=f"execute_{agent_name}"):
                if query.strip():
                    AgentInterface._execute_query(agent_creator, query, agent_name)
                else:
                    st.warning("Please enter a query first.")
        
        with col2:
            if st.button("🧹 Clear", key=f"clear_{agent_name}"):
                st.session_state.current_query = ""
                st.rerun()
    
    @staticmethod
    def _execute_query(agent_creator: Callable, query: str, agent_name: str):
        """Execute a query with the specified agent."""
        try:
            with st.spinner(f"🤖 {agent_name} is working..."):
                # Create agent
                agent = agent_creator()
                
                # Execute query
                result = agent.invoke({"input": query})
                response = result.get("output", "No response received")
                
                # Display result
                st.markdown(f"### 🤖 {agent_name} Response")
                
                # Use expandable section for long responses
                if len(response) > 500:
                    with st.expander("📋 Full Response", expanded=True):
                        st.write(response)
                else:
                    st.write(response)
                
                # Add to chat history
                ChatHistory.add_to_history(agent_name, query, response)
                
                st.success("✅ Query completed successfully!")
                
        except Exception as e:
            st.error(f"❌ Error executing query: {str(e)}")
            
            # Show detailed error in expander
            with st.expander("🔍 Error Details"):
                st.error(f"📋 Traceback: {traceback.format_exc()}")
    
    @staticmethod
    def show_collaborative_interface():
        """Show interface for collaborative workflow."""
        st.markdown("## 🤝 Collaborative Workflow")
        
        st.info("""
        In collaborative mode, agents can delegate tasks to each other automatically.
        This is useful for complex queries that require multiple types of expertise.
        """)
        
        # Example collaborative queries
        collaborative_examples = [
            "Analyze sales trends and build a prediction model",
            "Assess data quality, create a cleaned dataset, and generate insights",
            "Build a customer segmentation model and create a dashboard",
            "Optimize database performance and create monitoring reports"
        ]
        
        with st.expander("💡 Example Collaborative Queries"):
            for i, example in enumerate(collaborative_examples):
                if st.button(f"📝 {example}", key=f"collab_example_{i}"):
                    st.session_state.current_collab_query = example
        
        # Query input
        query = st.text_area(
            "Enter your collaborative query:",
            value=st.session_state.get('current_collab_query', ''),
            height=100,
            key="collab_query_input",
            placeholder="Enter a complex query that might require multiple agents..."
        )
        
        col1, col2 = st.columns([1, 4])
        
        with col1:
            if st.button("🤝 Execute Collaborative", type="primary"):
                if query.strip():
                    AgentInterface._execute_collaborative_query(query)
                else:
                    st.warning("Please enter a query first.")
        
        with col2:
            if st.button("🧹 Clear Collaborative Query"):
                st.session_state.current_collab_query = ""
                st.rerun()
    
    @staticmethod
    def _execute_collaborative_query(query: str):
        """Execute a collaborative query."""
        try:
            from ...workflows import CollaborativeWorkflow
            
            with st.spinner("🤝 Collaborative agents are working..."):
                workflow = CollaborativeWorkflow()
                result = workflow.execute(query)
                
                st.markdown("### 🤝 Collaborative Response")
                
                # Show step-by-step results
                for step_result in result["results"]:
                    with st.expander(f"Step {step_result['step']} - {step_result['agent']}", expanded=True):
                        st.write(step_result['content'])
                
                # Add to chat history as collaborative
                full_response = "\n\n".join([
                    f"Step {r['step']} ({r['agent']}): {r['content']}" 
                    for r in result["results"]
                ])
                
                ChatHistory.add_to_history("Collaborative", query, full_response)
                
                st.success("✅ Collaborative workflow completed!")
                
        except Exception as e:
            st.error(f"❌ Error in collaborative workflow: {str(e)}")
            
            with st.expander("🔍 Error Details"):
                st.error(f"📋 Traceback: {traceback.format_exc()}")