"""
Launch script for Data Pipeline Agents applications.
"""

import sys
import subprocess
import argparse
from pathlib import Path


def launch_web_interface():
    """Launch the web interface."""
    print("🚀 Starting Data Pipeline Agents Web Interface...")
    
    # Get the path to the web app module
    web_app_path = Path(__file__).parent.parent / "web" / "app.py"
    
    cmd = [
        sys.executable, "-m", "streamlit", "run",
        str(web_app_path),
        "--server.port", "8502",
        "--server.address", "localhost",
        "--browser.gatherUsageStats", "false"
    ]
    
    try:
        subprocess.run(cmd)
    except KeyboardInterrupt:
        print("\n👋 Web interface stopped.")
    except Exception as e:
        print(f"❌ Error launching web interface: {e}")


def launch_cli():
    """Launch the CLI interface."""
    from ..cli import main
    main()


def launch_collaborative():
    """Launch collaborative workflow."""
    if len(sys.argv) < 3:
        print("Usage: launch-agents collaborative 'Your query here'")
        return
    
    query = " ".join(sys.argv[2:])
    
    try:
        from ..workflows import CollaborativeWorkflow
        
        print("🤝 Starting Collaborative Workflow...")
        workflow = CollaborativeWorkflow()
        result = workflow.execute(query)
        
        for step_result in result["results"]:
            print(f"\n🤖 Step {step_result['step']} - {step_result['agent']}")
            print("-" * 40)
            print(step_result['content'])
        
        print(f"\n✅ Collaborative workflow completed!")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Main launch script entry point."""
    parser = argparse.ArgumentParser(
        description="Launch Data Pipeline Agents applications",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  launch-agents web                  # Start web interface
  launch-agents cli                  # Start CLI interface  
  launch-agents collaborative "query"   # Run collaborative workflow
        """
    )
    
    parser.add_argument(
        "mode", 
        choices=["web", "cli", "collaborative"],
        help="Launch mode"
    )
    
    parser.add_argument(
        "query",
        nargs="*",
        help="Query for collaborative mode"
    )
    
    if len(sys.argv) == 1:
        parser.print_help()
        return
    
    args = parser.parse_args()
    
    if args.mode == "web":
        launch_web_interface()
    elif args.mode == "cli":
        launch_cli()
    elif args.mode == "collaborative":
        if not args.query:
            print("❌ Collaborative mode requires a query")
            parser.print_help()
            return
        
        # Add query back to sys.argv for launch_collaborative
        sys.argv = sys.argv[:2] + args.query
        launch_collaborative()


if __name__ == "__main__":
    main()