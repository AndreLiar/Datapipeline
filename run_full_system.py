#!/usr/bin/env python3
"""
Complete Data Pipeline Agent System with All Interfaces
- FastAPI REST API (port 8000)
- Streamlit Interactive Web Interface (port 8501) 
- CLI Interface
- Agent Chat Capabilities
"""

import sys
import os
import subprocess
import time
import signal
import threading
from pathlib import Path

# Add the src directory to Python path
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

def start_fastapi_server():
    """Start the FastAPI server with production features."""
    print("🚀 Starting FastAPI Server on http://localhost:8000...")
    
    # Import after path setup
    try:
        from data_pipeline_agents.api.main import app
        import uvicorn
        
        uvicorn.run(
            app, 
            host="0.0.0.0", 
            port=8000,
            log_level="info"
        )
    except Exception as e:
        print(f"❌ FastAPI server failed: {e}")
        # Fallback to simplified version
        print("🔄 Starting simplified FastAPI server...")
        exec(open('run_unified_simple.py').read())

def start_streamlit_app():
    """Start the Streamlit interactive interface."""
    print("📱 Starting Streamlit Interface on http://localhost:8501...")
    
    try:
        # Change to src directory for proper imports
        streamlit_cmd = [
            sys.executable, "-m", "streamlit", "run", 
            str(src_path / "data_pipeline_agents" / "web" / "app.py"),
            "--server.port=8501",
            "--server.address=0.0.0.0",
            "--theme.primaryColor=#3498db",
            "--theme.backgroundColor=#f5f5f5"
        ]
        
        subprocess.run(streamlit_cmd, cwd=str(src_path))
        
    except Exception as e:
        print(f"❌ Streamlit failed: {e}")
        print("💡 Try: pip install streamlit")

def show_cli_examples():
    """Show CLI usage examples."""
    print("\n🖥️  CLI Interface Examples:")
    print("=" * 50)
    print("# Basic agent query:")
    print("python -m data_pipeline_agents.cli 'Analyze customer data'")
    print("\n# Collaborative workflow:")
    print("python -m data_pipeline_agents.cli --collaborative 'Build ML model for sales prediction'")
    print("\n# Simple routing:")
    print("python -m data_pipeline_agents.cli --simple 'How many customers do we have?'")
    print("=" * 50)

def start_full_system():
    """Start the complete system with all interfaces."""
    print("🎯 Data Pipeline Agents - Complete System Launcher")
    print("=" * 60)
    
    # Check if we have required dependencies
    missing_deps = []
    try:
        import streamlit
    except ImportError:
        missing_deps.append("streamlit")
    
    try:
        import fastapi
    except ImportError:
        missing_deps.append("fastapi")
    
    if missing_deps:
        print(f"⚠️  Missing dependencies: {', '.join(missing_deps)}")
        print("Install with: pip install streamlit fastapi uvicorn")
        return
    
    print("✅ All dependencies found!")
    print("\nChoose how to run the system:")
    print("1. 🚀 FastAPI Only (REST API)")
    print("2. 📱 Streamlit Only (Interactive Web UI)")
    print("3. 🌟 Both FastAPI + Streamlit (Full System)")
    print("4. 🖥️  CLI Examples")
    print("5. 🧪 Test CLI (Quick Demo)")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == "1":
        start_fastapi_server()
    elif choice == "2":
        start_streamlit_app()
    elif choice == "3":
        print("🌟 Starting Full System (FastAPI + Streamlit)...")
        print("📝 Note: FastAPI will start on port 8000, Streamlit on port 8501")
        
        # Start FastAPI in background thread
        fastapi_thread = threading.Thread(target=start_fastapi_server, daemon=True)
        fastapi_thread.start()
        
        # Wait a bit for FastAPI to start
        time.sleep(3)
        
        # Start Streamlit in main thread
        start_streamlit_app()
        
    elif choice == "4":
        show_cli_examples()
    elif choice == "5":
        print("🧪 Testing CLI with sample query...")
        try:
            from data_pipeline_agents.cli import main as cli_main
            
            # Simulate CLI args
            sys.argv = ["cli", "Show me a summary of our data pipeline agents"]
            cli_main()
        except Exception as e:
            print(f"❌ CLI test failed: {e}")
            print("💡 Make sure all dependencies are installed")
    else:
        print("❌ Invalid choice")

def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        if sys.argv[1] == "--fastapi":
            start_fastapi_server()
        elif sys.argv[1] == "--streamlit":
            start_streamlit_app()
        elif sys.argv[1] == "--cli":
            show_cli_examples()
        else:
            print("Usage: python run_full_system.py [--fastapi|--streamlit|--cli]")
    else:
        start_full_system()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 Shutting down...")
        sys.exit(0)