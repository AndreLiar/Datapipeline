"""
Main FastAPI application for Data Pipeline Agents
Unified production-ready API with enterprise features
"""

import asyncio
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer

from ..security.auth_service import AuthService, get_current_user
from ..monitoring.metrics_collector import metrics_collector
from ..monitoring.alert_manager import alert_manager
from ..services.performance_optimizer import performance_optimizer
from ..services.load_balancer import load_balancer

logger = logging.getLogger(__name__)

# Global services
auth_service = AuthService()
security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("🚀 Starting Data Pipeline Agents API...")
    
    try:
        # Initialize services
        await auth_service.initialize()
        await metrics_collector.start()
        await alert_manager.start()
        await performance_optimizer.initialize()
        await load_balancer.start()
        
        logger.info("✅ All services initialized successfully")
        yield
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize services: {e}")
        raise
    
    finally:
        # Shutdown
        logger.info("🛑 Shutting down services...")
        try:
            await metrics_collector.stop()
            await alert_manager.stop()
            await load_balancer.stop()
            logger.info("✅ Services shut down gracefully")
        except Exception as e:
            logger.error(f"❌ Error during shutdown: {e}")

def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    app = FastAPI(
        title="Data Pipeline Agents API",
        description="Enterprise-grade multi-agent data pipeline system",
        version="4.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Include routers
    from .routes import auth, workflows, agents, system, templates
    
    app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
    app.include_router(workflows.router, prefix="/api/v1/workflows", tags=["Workflows"])
    app.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
    app.include_router(system.router, prefix="/api/v1/system", tags=["System"])
    app.include_router(templates.router, prefix="/api/v1/templates", tags=["Templates"])
    
    # Health check endpoint
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {
            "status": "healthy",
            "service": "data-pipeline-agents",
            "version": "4.0.0"
        }
    
    # Root redirect
    @app.get("/")
    async def root():
        """Redirect to dashboard"""
        return RedirectResponse(url="/dashboard")
    
    # Dashboard endpoint
    @app.get("/dashboard", response_class=HTMLResponse)
    async def dashboard():
        """Serve the unified dashboard"""
        dashboard_path = Path(__file__).parent.parent / "web" / "fastapi" / "dashboard.html"
        if dashboard_path.exists():
            return HTMLResponse(content=dashboard_path.read_text(), status_code=200)
        else:
            return HTMLResponse(
                content="""
                <html>
                <head><title>Dashboard</title></head>
                <body>
                    <h1>Data Pipeline Agents Dashboard</h1>
                    <p>Dashboard is being configured...</p>
                    <p><a href="/docs">View API Documentation</a></p>
                </body>
                </html>
                """,
                status_code=200
            )
    
    # Mount static files
    static_path = Path(__file__).parent.parent / "web" / "fastapi" / "static"
    if static_path.exists():
        app.mount("/static", StaticFiles(directory=str(static_path)), name="static")
    
    return app

# Create the app instance
app = create_app()