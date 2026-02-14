from fastapi import APIRouter
from app.models.responses import HealthResponse
from datetime import datetime
import ee

router = APIRouter(tags=["Health"])

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Check service health and GEE authentication status"""
    try:
        # Test GEE connection with a simple operation
        ee.Number(1).getInfo()
        gee_status = True
    except Exception as e:
        print(f"GEE health check failed: {e}")
        gee_status = False

    return HealthResponse(
        status="healthy" if gee_status else "degraded",
        gee_authenticated=gee_status,
        timestamp=datetime.utcnow().isoformat() + "Z"
    )
