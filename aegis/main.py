"""
FastAPI application factory.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from typing import AsyncGenerator
from contextlib import asynccontextmanager

from aegis.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan manager.
    Handles startup and shutdown logic.
    
    @param app {FastAPI} The FastAPI app instance.
    @returns {AsyncGenerator[None, None]} Lifespan context.
    """
    # Startup logic
    print(f"Starting AEGIS Control Plane v3.1.0 on port {settings.port}")
    yield
    # Shutdown logic
    print("Shutting down AEGIS Control Plane")

def create_app() -> FastAPI:
    """
    Creates and configures the FastAPI application instance.
    
    @returns {FastAPI} The configured app instance.
    """
    app = FastAPI(
        title="AEGIS Security Control Plane",
        version="3.1.0",
        description="Zero-Trust Agent Security Architecture",
        lifespan=lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    from aegis.api.router_health import router as health_router
    from aegis.api.router_sessions import router as sessions_router
    from aegis.api.router_execute import router as execute_router
    from aegis.api.router_audit import router as audit_router
    from aegis.api.router_redteam import router as redteam_router
    
    app.include_router(health_router)
    app.include_router(sessions_router)
    app.include_router(execute_router)
    app.include_router(audit_router)
    app.include_router(redteam_router)

    return app
app = create_app()
