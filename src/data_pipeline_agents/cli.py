"""
Command-line interface for the data pipeline agents.
"""

import sys
import argparse
from typing import Dict, Any

from .workflows import BasicRoutingWorkflow, CollaborativeWorkflow, SimpleRouter


def execute_basic_workflow(query: str) -> None:
    """Execute basic routing workflow."""
    print("🔄 Executing Basic Routing Workflow...")
    print(f"Query: {query}\n")
    
    workflow = BasicRoutingWorkflow()
    result = workflow.execute(query)
    
    for step_result in result["results"]:
        print(f"Agent: {step_result['agent']}")
        print(f"Response: {step_result['content']}")
        print("----")


def execute_collaborative_workflow(query: str) -> None:
    """Execute collaborative workflow."""
    print("🤝 Executing Collaborative Workflow...")
    print(f"Query: {query}\n")
    
    workflow = CollaborativeWorkflow()
    result = workflow.execute(query)
    
    for step_result in result["results"]:
        print(f"Step {step_result['step']} - Agent: {step_result['agent']}")
        print(f"Response: {step_result['content']}")
        print("----")


def execute_simple_routing(query: str) -> None:
    """Execute simple routing (single agent)."""
    print("📍 Executing Simple Routing...")
    print(f"Query: {query}\n")
    
    router = SimpleRouter()
    result = router.execute_query(query)
    
    print(f"Agent: {result['agent']}")
    print(f"Response: {result['output']}")
    print("----")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Data Pipeline Agents CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic routing (default)
  python -m data_pipeline_agents.cli "Show me customer demographics"
  
  # Collaborative workflow
  python -m data_pipeline_agents.cli --collaborative "Analyze sales trends and build a prediction model"
  
  # Simple routing (single agent)
  python -m data_pipeline_agents.cli --simple "How many customers do we have?"
        """
    )
    
    parser.add_argument(
        "query",
        nargs="+",
        help="Query to process"
    )
    
    parser.add_argument(
        "--collaborative",
        action="store_true",
        help="Use collaborative workflow (agents can delegate to each other)"
    )
    
    parser.add_argument(
        "--simple",
        action="store_true",
        help="Use simple routing (single agent response)"
    )
    
    args = parser.parse_args()
    
    if not args.query:
        parser.print_help()
        return
    
    query = " ".join(args.query)
    
    try:
        if args.collaborative:
            execute_collaborative_workflow(query)
        elif args.simple:
            execute_simple_routing(query)
        else:
            execute_basic_workflow(query)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()