from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.routes import health, satellite, analysis
from app.models.responses import ErrorResponse, ErrorDetail
from datetime import datetime
import ee
import json
import base64

# Initialize Earth Engine with appropriate authentication
def initialize_earth_engine():
    """Initialize Earth Engine with production or development credentials"""
    try:
        if settings.ENVIRONMENT == "production" and settings.GEE_SERVICE_ACCOUNT and settings.GEE_PRIVATE_KEY_BASE64:
            # PRODUCTION: Use service account
            print("🔐 Initializing Earth Engine with service account (PRODUCTION)...")

            # Decode base64 private key
            try:
                key_json = base64.b64decode(settings.GEE_PRIVATE_KEY_BASE64).decode('utf-8')
            except Exception as decode_error:
                print(f"❌ Failed to decode service account key: {decode_error}")
                raise

            # Create service account credentials (key_data expects JSON string, not dict)
            credentials = ee.ServiceAccountCredentials(
                email=settings.GEE_SERVICE_ACCOUNT,
                key_data=key_json
            )

            # Initialize with service account
            ee.Initialize(
                credentials=credentials,
                project=settings.GEE_PROJECT_ID
            )
            print(f"✅ Earth Engine initialized with service account: {settings.GEE_SERVICE_ACCOUNT}")

        else:
            # DEVELOPMENT: Use user authentication
            print("🔓 Initializing Earth Engine with user credentials (DEVELOPMENT)...")
            ee.Initialize(project=settings.GEE_PROJECT_ID)
            print(f"✅ Earth Engine initialized with project: {settings.GEE_PROJECT_ID}")

    except Exception as e:
        print(f"❌ Earth Engine initialization failed: {e}")
        if settings.ENVIRONMENT == "development":
            print("💡 Make sure you've run 'earthengine authenticate' locally")
        else:
            print("💡 Check GEE_SERVICE_ACCOUNT and GEE_PRIVATE_KEY_BASE64 environment variables")
        raise

# Initialize Earth Engine at module load
initialize_earth_engine()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Unified satellite data platform merging Sentinel-2 and Landsat data for analysis",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            success=False,
            error=ErrorDetail(
                code="HTTP_ERROR",
                message=str(exc.detail),
                details=None
            ),
            timestamp=datetime.utcnow().isoformat() + "Z"
        ).dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            success=False,
            error=ErrorDetail(
                code="INTERNAL_ERROR",
                message=str(exc),
                details=None
            ),
            timestamp=datetime.utcnow().isoformat() + "Z"
        ).dict()
    )

# Root endpoint
@app.get("/")
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational",
        "docs": "/docs",
        "health": "/health"
    }

# Include routers
app.include_router(health.router)
app.include_router(satellite.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")

# Startup event
@app.on_event("startup")
async def startup_event():
    print("=" * 50)
    print(f"🚀 {settings.APP_NAME} v{settings.APP_VERSION}")
    print(f"📡 GEE Project: {settings.GEE_PROJECT_ID}")
    print(f"🌐 Server: http://{settings.HOST}:{settings.PORT}")
    print(f"📚 Docs: http://localhost:{settings.PORT}/docs")
    print("=" * 50)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
