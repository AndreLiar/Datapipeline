#!/usr/bin/env python3
"""
Unified Data Pipeline Agent System Launcher
Runs the complete system from the unified src architecture
"""

import asyncio
import sys
import os
import logging
from pathlib import Path

# Add the src directory to Python path
project_root = Path(__file__).parent
src_path = project_root / "src"
sys.path.insert(0, str(src_path))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('unified_system.log')
    ]
)

logger = logging.getLogger(__name__)

class UnifiedSystem:
    def __init__(self):
        self.running = False
        
    async def start(self):
        """Start the unified system"""
        logger.info("🚀 Starting Unified Data Pipeline Agent System...")
        
        try:
            # Import from the unified src structure
            from data_pipeline_agents.api.main import app
            from data_pipeline_agents.config.production import settings
            
            logger.info(f"📊 Environment: {settings.__class__.__name__}")
            logger.info(f"🔧 Debug mode: {settings.debug}")
            logger.info(f"🌐 API Host: {settings.api_host}:{settings.api_port}")
            
            # Start the FastAPI server
            import uvicorn
            
            config = uvicorn.Config(
                app=app,
                host=settings.api_host,
                port=settings.api_port,
                log_level=settings.log_level.lower(),
                access_log=True,
                reload=settings.debug
            )
            
            server = uvicorn.Server(config)
            
            logger.info("✅ Unified system started successfully!")
            logger.info(f"📱 Dashboard: http://{settings.api_host}:{settings.api_port}/dashboard")
            logger.info(f"📚 API Docs: http://{settings.api_host}:{settings.api_port}/docs")
            logger.info(f"🔑 Login: admin / admin123")
            
            self.running = True
            await server.serve()
            
        except Exception as e:
            logger.error(f"❌ Failed to start unified system: {e}")
            raise
    
    async def stop(self):
        """Stop the unified system"""
        logger.info("🛑 Stopping unified system...")
        self.running = False

async def main():
    """Main entry point"""
    system = UnifiedSystem()
    
    try:
        await system.start()
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
    except Exception as e:
        logger.error(f"System error: {e}")
        return 1
    finally:
        await system.stop()
    
    return 0

if __name__ == "__main__":
    try:
        exit_code = asyncio.run(main())
        sys.exit(exit_code)
    except Exception as e:
        logger.error(f"Failed to start system: {e}")
        sys.exit(1)