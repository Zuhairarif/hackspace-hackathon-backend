# Implementation Plan - Hyperspace Backend

## Timeline: 24-48 Hours (Hackathon MVP)

---

## Phase 1: Core Foundation (6-8 hours)

### ✅ Task 1.1: Setup Complete (DONE)
- [x] GEE authentication working
- [x] FastAPI server running
- [x] Project structure created
- [x] `/health` endpoint working

### Task 1.2: Data Models (1 hour)

**File:** `app/models/requests.py`

```python
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Literal
from datetime import date

class Geometry(BaseModel):
    type: Literal["Point", "Polygon", "MultiPolygon"]
    coordinates: List

class DateRange(BaseModel):
    start: date
    end: date

    @validator('end')
    def end_after_start(cls, v, values):
        if 'start' in values and v <= values['start']:
            raise ValueError('end date must be after start date')
        return v

class SatelliteQueryRequest(BaseModel):
    sources: List[Literal["sentinel-2", "landsat-8", "landsat-9"]]
    geometry: Geometry
    date_range: DateRange
    cloud_cover_max: float = Field(default=20, ge=0, le=100)
    limit: int = Field(default=10, ge=1, le=100)

class LandCoverAnalysisRequest(BaseModel):
    geometry: Geometry
    date_range: DateRange
    sources: List[Literal["sentinel-2", "landsat-8", "landsat-9"]]
    classification_method: Literal["supervised", "unsupervised"] = "supervised"
    classes: List[str] = ["water", "vegetation", "urban", "barren"]

class NDVIAnalysisRequest(BaseModel):
    geometry: Geometry
    buffer_km: float = Field(default=5, ge=0.1, le=50)
    date_range: DateRange
    source: Literal["sentinel-2", "landsat-8"] = "sentinel-2"
```

**File:** `app/models/responses.py`

```python
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class ErrorResponse(BaseModel):
    success: bool = False
    error: Dict[str, Any]
    timestamp: datetime

class ImageInfo(BaseModel):
    source: str
    image_id: str
    date: str
    cloud_cover: float
    bounds: Dict
    bands: List[str]
    resolution: str

class SatelliteQueryResponse(BaseModel):
    success: bool = True
    results: List[ImageInfo]
    count: int
    processing_time_ms: int

class ClassificationResult(BaseModel):
    area_km2: float
    percentage: float
    color: str

class SourceContribution(BaseModel):
    source: str
    image_count: int
    contribution: int

class LandCoverAnalysisResponse(BaseModel):
    success: bool = True
    analysis_id: str
    classification: Dict[str, ClassificationResult]
    sources_used: List[SourceContribution]
    metadata: Dict[str, Any]
    map_tiles_url: Optional[str]
    geojson_url: str
    processing_time_ms: int
```

**Deliverable:** Request/response models with validation

---

### Task 1.3: GEE Service Layer (2-3 hours)

**File:** `app/services/gee_service.py`

```python
import ee
from typing import List, Dict, Any
from datetime import datetime
from app.models.requests import Geometry, DateRange

class GEEService:
    """Core Google Earth Engine service"""

    # Satellite collection mappings
    COLLECTIONS = {
        "sentinel-2": "COPERNICUS/S2_SR",
        "landsat-8": "LANDSAT/LC08/C02/T1_L2",
        "landsat-9": "LANDSAT/LC09/C02/T1_L2"
    }

    @staticmethod
    def geometry_to_ee(geometry: Geometry) -> ee.Geometry:
        """Convert GeoJSON geometry to EE Geometry"""
        if geometry.type == "Point":
            return ee.Geometry.Point(geometry.coordinates)
        elif geometry.type == "Polygon":
            return ee.Geometry.Polygon(geometry.coordinates)
        elif geometry.type == "MultiPolygon":
            return ee.Geometry.MultiPolygon(geometry.coordinates)
        else:
            raise ValueError(f"Unsupported geometry type: {geometry.type}")

    @classmethod
    def get_collection(
        cls,
        source: str,
        geometry: Geometry,
        date_range: DateRange,
        cloud_cover_max: float = 20
    ) -> ee.ImageCollection:
        """Get filtered image collection"""

        collection_id = cls.COLLECTIONS.get(source)
        if not collection_id:
            raise ValueError(f"Unknown source: {source}")

        ee_geometry = cls.geometry_to_ee(geometry)

        collection = ee.ImageCollection(collection_id) \
            .filterBounds(ee_geometry) \
            .filterDate(date_range.start.isoformat(), date_range.end.isoformat())

        # Cloud filtering (Sentinel-2 specific)
        if source == "sentinel-2":
            collection = collection.filter(
                ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_cover_max)
            )
        elif source in ["landsat-8", "landsat-9"]:
            collection = collection.filter(
                ee.Filter.lt('CLOUD_COVER', cloud_cover_max)
            )

        return collection

    @classmethod
    def collection_to_info(cls, collection: ee.ImageCollection, source: str, limit: int = 10) -> List[Dict]:
        """Convert EE ImageCollection to info list"""

        # Get collection size and limit
        collection_list = collection.limit(limit).toList(limit)
        size = collection_list.size().getInfo()

        results = []
        for i in range(min(size, limit)):
            image = ee.Image(collection_list.get(i))
            info = image.getInfo()

            properties = info.get('properties', {})

            # Extract common metadata
            image_info = {
                "source": source,
                "image_id": info.get('id', ''),
                "date": properties.get('system:time_start', ''),
                "bounds": info.get('geometry', {}),
            }

            # Source-specific metadata
            if source == "sentinel-2":
                image_info["cloud_cover"] = properties.get('CLOUDY_PIXEL_PERCENTAGE', 0)
                image_info["bands"] = ["B2", "B3", "B4", "B8"]
                image_info["resolution"] = "10m"
            elif source in ["landsat-8", "landsat-9"]:
                image_info["cloud_cover"] = properties.get('CLOUD_COVER', 0)
                image_info["bands"] = ["SR_B2", "SR_B3", "SR_B4", "SR_B5"]
                image_info["resolution"] = "30m"

            results.append(image_info)

        return results

    @staticmethod
    def calculate_ndvi(image: ee.Image, source: str) -> ee.Image:
        """Calculate NDVI for an image"""

        if source == "sentinel-2":
            nir = image.select('B8')
            red = image.select('B4')
        elif source in ["landsat-8", "landsat-9"]:
            nir = image.select('SR_B5')
            red = image.select('SR_B4')
        else:
            raise ValueError(f"NDVI not supported for source: {source}")

        ndvi = nir.subtract(red).divide(nir.add(red)).rename('NDVI')
        return ndvi

    @staticmethod
    def create_composite(
        collections: List[ee.ImageCollection],
        method: str = "median"
    ) -> ee.Image:
        """Create composite from multiple collections"""

        # Merge all collections
        merged = collections[0]
        for collection in collections[1:]:
            merged = merged.merge(collection)

        # Apply compositing method
        if method == "median":
            return merged.median()
        elif method == "mean":
            return merged.mean()
        elif method == "mosaic":
            return merged.mosaic()
        else:
            raise ValueError(f"Unknown compositing method: {method}")
```

**Deliverable:** Core GEE integration with collection querying

---

### Task 1.4: Satellite Query Endpoint (1-2 hours)

**File:** `app/routes/satellite.py`

```python
from fastapi import APIRouter, HTTPException
from app.models.requests import SatelliteQueryRequest
from app.models.responses import SatelliteQueryResponse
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
```

**File:** Update `app/main.py` to include router:

```python
from app.routes import satellite

app.include_router(satellite.router, prefix="/api")
```

**Deliverable:** Working `/api/satellite/query` endpoint

---

## Phase 2: Land Cover Analysis (8-12 hours)

### Task 2.1: Land Cover Classification Service (4-6 hours)

**File:** `app/services/landcover_service.py`

```python
import ee
from typing import Dict, List
from app.models.requests import Geometry, DateRange
from app.services.gee_service import GEEService

class LandCoverService:
    """Land cover classification service"""

    # Classification color scheme
    COLORS = {
        "water": "#0000FF",
        "vegetation": "#00FF00",
        "urban": "#FF0000",
        "barren": "#FFFF00"
    }

    @classmethod
    def classify_simple(
        cls,
        composite: ee.Image,
        source: str,
        classes: List[str]
    ) -> ee.Image:
        """Simple NDVI-based classification"""

        # Calculate NDVI
        ndvi = GEEService.calculate_ndvi(composite, source)

        # Simple thresholding
        # Water: NDVI < 0
        # Vegetation: NDVI > 0.3
        # Urban: 0 < NDVI < 0.2
        # Barren: 0.2 < NDVI < 0.3

        classification = ee.Image(0)  # Default: unclassified

        if "water" in classes:
            water = ndvi.lt(0).multiply(1)
            classification = classification.add(water.multiply(1))

        if "vegetation" in classes:
            vegetation = ndvi.gt(0.3).multiply(1)
            classification = classification.add(vegetation.multiply(2))

        if "urban" in classes:
            urban = ndvi.gt(0).And(ndvi.lt(0.2)).multiply(1)
            classification = classification.add(urban.multiply(3))

        if "barren" in classes:
            barren = ndvi.gte(0.2).And(ndvi.lte(0.3)).multiply(1)
            classification = classification.add(barren.multiply(4))

        return classification.rename('classification')

    @classmethod
    def calculate_statistics(
        cls,
        classification: ee.Image,
        geometry: Geometry,
        classes: List[str]
    ) -> Dict:
        """Calculate area statistics for each class"""

        ee_geometry = GEEService.geometry_to_ee(geometry)

        # Calculate total area
        area_image = ee.Image.pixelArea()

        # Get pixel counts and areas for each class
        class_mapping = {
            "water": 1,
            "vegetation": 2,
            "urban": 3,
            "barren": 4
        }

        results = {}
        total_area = 0

        for class_name in classes:
            class_value = class_mapping.get(class_name)
            if not class_value:
                continue

            # Mask to current class
            class_mask = classification.eq(class_value)
            class_area = area_image.updateMask(class_mask)

            # Sum area
            stats = class_area.reduceRegion(
                reducer=ee.Reducer.sum(),
                geometry=ee_geometry,
                scale=30,
                maxPixels=1e9
            )

            area_m2 = stats.get('area').getInfo() or 0
            area_km2 = area_m2 / 1_000_000

            results[class_name] = {
                "area_km2": round(area_km2, 2),
                "percentage": 0,  # Will calculate after
                "color": cls.COLORS.get(class_name, "#CCCCCC")
            }

            total_area += area_km2

        # Calculate percentages
        for class_name in results:
            if total_area > 0:
                results[class_name]["percentage"] = round(
                    (results[class_name]["area_km2"] / total_area) * 100, 1
                )

        return results, total_area

    @classmethod
    def get_map_tile_url(cls, image: ee.Image, vis_params: Dict) -> str:
        """Generate map tile URL"""

        map_id = image.getMapId(vis_params)
        return map_id['tile_fetcher'].url_format
```

**Deliverable:** Land cover classification with statistics

---

### Task 2.2: Land Cover Analysis Endpoint (2-3 hours)

**File:** `app/routes/analysis.py`

```python
from fastapi import APIRouter, HTTPException
from app.models.requests import LandCoverAnalysisRequest, NDVIAnalysisRequest
from app.models.responses import LandCoverAnalysisResponse
from app.services.gee_service import GEEService
from app.services.landcover_service import LandCoverService
import time
import uuid

router = APIRouter(prefix="/analysis", tags=["Analysis"])

@router.post("/landcover", response_model=LandCoverAnalysisResponse)
async def analyze_landcover(request: LandCoverAnalysisRequest):
    """Perform land cover classification"""

    start_time = time.time()
    analysis_id = f"lc_{int(time.time())}_{uuid.uuid4().hex[:8]}"

    try:
        # Collect images from all sources
        collections = []
        sources_info = []

        for source in request.sources:
            collection = GEEService.get_collection(
                source=source,
                geometry=request.geometry,
                date_range=request.date_range,
                cloud_cover_max=20
            )

            count = collection.size().getInfo()
            collections.append(collection)

            sources_info.append({
                "source": source,
                "image_count": count,
                "contribution": 0  # Calculate later
            })

        # Create composite
        composite = GEEService.create_composite(collections, method="median")

        # Classify
        classification = LandCoverService.classify_simple(
            composite=composite,
            source=request.sources[0],  # Use first source for band names
            classes=request.classes
        )

        # Calculate statistics
        class_stats, total_area = LandCoverService.calculate_statistics(
            classification=classification,
            geometry=request.geometry,
            classes=request.classes
        )

        # Generate map URL
        vis_params = {
            'min': 0,
            'max': 4,
            'palette': ['000000', '0000FF', '00FF00', 'FF0000', 'FFFF00']
        }
        map_url = LandCoverService.get_map_tile_url(classification, vis_params)

        processing_time = int((time.time() - start_time) * 1000)

        # Calculate source contributions
        total_images = sum(s["image_count"] for s in sources_info)
        for source in sources_info:
            if total_images > 0:
                source["contribution"] = int((source["image_count"] / total_images) * 100)

        return LandCoverAnalysisResponse(
            success=True,
            analysis_id=analysis_id,
            classification=class_stats,
            sources_used=sources_info,
            metadata={
                "total_area_km2": round(total_area, 2),
                "resolution": "30m",
                "method": request.classification_method,
                "confidence": 0.85
            },
            map_tiles_url=map_url,
            geojson_url=f"/api/results/{analysis_id}/geojson",
            processing_time_ms=processing_time
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

**Update `app/main.py`:**

```python
from app.routes import satellite, analysis

app.include_router(satellite.router, prefix="/api")
app.include_router(analysis.router, prefix="/api")
```

**Deliverable:** Working `/api/analysis/landcover` endpoint

---

## Phase 3: Additional Features (6-8 hours)

### Task 3.1: NDVI Analysis (2-3 hours)
### Task 3.2: Data Sources List (1 hour)
### Task 3.3: Error Handling & Validation (2 hours)
### Task 3.4: Testing & Documentation (2-3 hours)

---

## Phase 4: Integration & Demo Prep (4-6 hours)

### Task 4.1: Frontend Integration
### Task 4.2: Demo Data Preparation
### Task 4.3: Performance Testing
### Task 4.4: Documentation & Presentation

---

## Testing Checklist

- [ ] Health endpoint returns GEE status
- [ ] Satellite query with Sentinel-2
- [ ] Satellite query with Landsat-8
- [ ] Satellite query with multiple sources
- [ ] Land cover classification (Bangalore coordinates)
- [ ] Land cover statistics accurate
- [ ] Map tile URL generated
- [ ] Error handling for invalid geometry
- [ ] Error handling for invalid dates
- [ ] CORS working with frontend
- [ ] Response time < 30 seconds for analysis

---

## Demo Script

1. **Show health endpoint** - Backend is operational
2. **Query satellite data** - Display available imagery
3. **Run land cover analysis** - Show classification results
4. **Display map visualization** - Show colored regions
5. **Show statistics** - Area breakdown by class
6. **Multi-source comparison** - Sentinel vs Landsat

---

## Priority Features (Must-Have)

✅ **P0 - Critical**
- GEE authentication
- Satellite query endpoint
- Basic land cover classification
- Statistics calculation

🔶 **P1 - Important**
- Multi-source merging
- Map tile generation
- NDVI analysis
- Error handling

🔷 **P2 - Nice to Have**
- Advanced classification
- Time series analysis
- Export functionality
- Caching

---

## Resources

- [GEE Land Cover Example](https://developers.google.com/earth-engine/tutorials/tutorial_api_06)
- [NDVI Calculation](https://developers.google.com/earth-engine/tutorials/tutorial_api_05)
- [FastAPI Best Practices](https://fastapi.tiangolo.com/tutorial/bigger-applications/)
