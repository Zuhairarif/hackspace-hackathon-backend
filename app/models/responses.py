from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[Dict[str, Any]] = None

class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail
    timestamp: str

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
    image_count: int
    land_cover_distribution: Optional[Dict[str, float]] = None
    metadata: Dict[str, Any]
    map_tiles_url: Optional[str] = None
    geojson_url: str
    processing_time_ms: int

class NDVIStats(BaseModel):
    mean: float
    min: float
    max: float
    std_dev: float

class NDVITimeSeries(BaseModel):
    date: str
    ndvi: float

class NDVIAnalysisResponse(BaseModel):
    success: bool = True
    statistics: NDVIStats
    time_series: List[NDVITimeSeries]
    vegetation_health: str
    image_count: int
    map_url: Optional[str] = None
    processing_time_ms: int

class CompositeStatistics(BaseModel):
    mean_cloud_cover: float
    composite_method: str
    bands_included: List[str]

class MergeCompositeResponse(BaseModel):
    success: bool = True
    composite_id: str
    sources_merged: Dict[str, int]
    total_images: int
    date_coverage: Dict[str, str]
    map_tiles_url: Optional[str] = None
    statistics: CompositeStatistics
    download_url: str
    processing_time_ms: int

class DataSource(BaseModel):
    id: str
    name: str
    provider: str
    collection_id: str
    resolution: str
    bands: List[str]
    temporal_coverage: str
    revisit_days: int
    available: bool

class DataSourcesResponse(BaseModel):
    sources: List[DataSource]

class ComparisonResult(BaseModel):
    classification: Optional[Dict[str, ClassificationResult]] = None
    quality_score: float
    image_count: int
    mean_cloud_cover: float
    mean_ndvi: Optional[float] = None

class ComparisonSummary(BaseModel):
    agreement_percentage: float
    differences: Dict[str, float]
    recommendation: str

class CompareSourcesResponse(BaseModel):
    success: bool = True
    comparison_id: str
    comparison: Dict[str, ComparisonResult]
    comparison_summary: ComparisonSummary
    processing_time_ms: int

class HealthResponse(BaseModel):
    status: str
    gee_authenticated: bool
    timestamp: str
