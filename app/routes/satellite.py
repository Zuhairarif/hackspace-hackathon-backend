from fastapi import APIRouter, HTTPException
from app.models.requests import SatelliteQueryRequest
from app.models.responses import SatelliteQueryResponse, DataSourcesResponse, DataSource
from app.services.gee_service import GEEService
import time

router = APIRouter(prefix="/satellite", tags=["Satellite"])

@router.post("/query", response_model=SatelliteQueryResponse)
async def query_satellite_data(request: SatelliteQueryRequest):
    """Query satellite imagery from multiple sources"""

    start_time = time.time()
    all_results = []

    try:
        for source in request.sources:
            # Get collection
            collection = GEEService.get_collection(
                source=source,
                geometry=request.geometry,
                date_range=request.date_range,
                cloud_cover_max=request.cloud_cover_max
            )

            # Convert to info
            results = GEEService.collection_to_info(collection, source, request.limit)
            all_results.extend(results)

        processing_time = int((time.time() - start_time) * 1000)

        return SatelliteQueryResponse(
            success=True,
            results=all_results,
            count=len(all_results),
            processing_time_ms=processing_time
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources", response_model=DataSourcesResponse)
async def get_data_sources():
    """List all available satellite data sources"""

    sources = [
        DataSource(
            id="sentinel-2",
            name="Sentinel-2 MSI",
            provider="ESA/Copernicus",
            collection_id="COPERNICUS/S2_SR",
            resolution="10m-60m",
            bands=["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B9", "B11", "B12"],
            temporal_coverage="2015-06-23 to present",
            revisit_days=5,
            available=True
        ),
        DataSource(
            id="landsat-8",
            name="Landsat 8 OLI/TIRS",
            provider="USGS",
            collection_id="LANDSAT/LC08/C02/T1_L2",
            resolution="30m",
            bands=["SR_B1", "SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"],
            temporal_coverage="2013-04-11 to present",
            revisit_days=16,
            available=True
        ),
        DataSource(
            id="landsat-9",
            name="Landsat 9 OLI-2/TIRS-2",
            provider="USGS",
            collection_id="LANDSAT/LC09/C02/T1_L2",
            resolution="30m",
            bands=["SR_B1", "SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"],
            temporal_coverage="2021-10-31 to present",
            revisit_days=16,
            available=True
        ),
        DataSource(
            id="isro-resourcesat",
            name="ISRO ResourceSat-2/2A LISS-III",
            provider="ISRO",
            collection_id="ISRO/RESOURCESAT",
            resolution="23.5m",
            bands=["Green", "Red", "NIR", "SWIR"],
            temporal_coverage="2011-10-17 to present",
            revisit_days=24,
            available=True
        )
    ]

    return DataSourcesResponse(sources=sources)
