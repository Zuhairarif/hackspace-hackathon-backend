from pydantic import BaseModel, Field, field_validator
from typing import List, Literal

class Geometry(BaseModel):
    type: Literal["Point", "Polygon", "MultiPolygon"]
    coordinates: List

    @field_validator('coordinates')
    @classmethod
    def validate_coordinates(cls, v):
        from app.utils.validators import validate_geometry_bounds
        validate_geometry_bounds(v)
        return v

class DateRange(BaseModel):
    start: str = Field(..., description="Start date in DD-MM-YYYY format")
    end: str = Field(..., description="End date in DD-MM-YYYY format")

    @field_validator('start', 'end')
    @classmethod
    def validate_date_format(cls, v):
        from app.utils.validators import parse_dd_mm_yyyy
        parse_dd_mm_yyyy(v)  # Validates format
        return v

class SatelliteQueryRequest(BaseModel):
    sources: List[Literal["sentinel-2", "landsat-8", "landsat-9", "isro-resourcesat"]]
    geometry: Geometry
    date_range: DateRange
    cloud_cover_max: float = Field(default=20, ge=0, le=100)
    limit: int = Field(default=10, ge=1, le=100)

class LandCoverAnalysisRequest(BaseModel):
    geometry: Geometry
    date_range: DateRange
    sources: List[Literal["sentinel-2", "landsat-8", "landsat-9", "isro-resourcesat"]]
    classification_method: Literal["supervised", "unsupervised"] = "supervised"
    classes: List[str] = ["water", "vegetation", "urban", "barren"]

class NDVIAnalysisRequest(BaseModel):
    geometry: Geometry
    buffer_km: float = Field(default=5, ge=0.1, le=50)
    date_range: DateRange
    source: Literal["sentinel-2", "landsat-8", "landsat-9", "isro-resourcesat"] = "sentinel-2"

class MergeCompositeRequest(BaseModel):
    geometry: Geometry
    date_range: DateRange
    sources: List[Literal["sentinel-2", "landsat-8", "landsat-9", "isro-resourcesat"]]
    merge_method: Literal["median", "mean", "mosaic"] = "median"
    bands: List[str] = ["red", "green", "blue", "nir"]
    cloud_mask: bool = True

class CompareSourcesRequest(BaseModel):
    geometry: Geometry
    date_range: DateRange
    sources: List[Literal["sentinel-2", "landsat-8", "landsat-9", "isro-resourcesat"]]
    analysis_type: Literal["landcover", "ndvi"] = "landcover"
    comparison_metrics: List[str] = ["accuracy", "resolution", "availability"]
