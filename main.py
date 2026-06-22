"""
DesignForge AI - Main FastAPI Application
Converts design images to production-ready code
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.routers import analyze, generate
from app.models import HealthResponse
from app.routers import analyze, generate, github
from app.routers import analyze, generate, github, chat

# Load settings
settings = get_settings()

# Create FastAPI app
app = FastAPI(
    title="DesignForge AI API",
    description="AI-powered design-to-code platform",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://0.0.0.0:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
        "https://frontend-6z0qz5dee-suriya-anands-projects.vercel.app",
    ],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analyze.router)
app.include_router(generate.router)
app.include_router(github.router)
app.include_router(chat.router)
# Root endpoint
@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check"""
    return HealthResponse(
        status="healthy",
        environment=settings.environment,
        version="1.0.0"
    )

@app.get("/health", response_model=HealthResponse)
async def health():
    """Detailed health check"""
    return HealthResponse(
        status="healthy",
        environment=settings.environment,
        version="1.0.0"
    )

# Startup event
@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    print("🚀 DesignForge AI starting...")
    print(f"📍 Environment: {settings.environment}")
    print(f"🔑 Gemini API: {'✓ Configured' if settings.gemini_api_key else '✗ Missing'}")
    print(f"💾 Supabase: {'✓ Configured' if settings.supabase_url else '✗ Missing'}")
    print(f"🔍 Qdrant: {'✓ Configured' if settings.qdrant_url else '✗ Missing'}")
    print("✨ Ready to accept requests!")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    print("👋 DesignForge AI shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )