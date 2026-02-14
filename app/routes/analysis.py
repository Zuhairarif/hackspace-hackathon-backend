from fastapi import APIRouter, HTTPException
from app.models.requests import (
    LandCoverAnalysisRequest,
    NDVIAnalysisRequest,
    MergeCompositeRequest,
    CompareSourcesRequest
)
from app.models.responses import (
    LandCoverAnalysisResponse,
    NDVIAnalysisResponse,
    MergeCompositeResponse,
    CompareSourcesResponse,
    NDVITimeSeries,
    ComparisonResult,
    ComparisonSummary,
    CompositeStatistics
)
from app.services.gee_service import GEEService
from app.services.landcover_service import LandCoverService
from app.utils.validators import format_to_dd_mm_yyyy
import time
import uuid
import ee

router = APIRouter(prefix="/analysis", tags=["Analysis"])

@router.post("/landcover", response_model=LandCoverAnalysisResponse)
async def analyze_landcover(request: LandCoverAnalysisRequest):
    """Perform land cover classification"""

    start_time = time.time()
    analysis_id = f"lc_{int(time.time())}_{uuid.uuid4().hex[:8]}"

    try:
        # Auto-buffer Point geometries to create an area for analysis
        # Use 1km buffer (1000m) for meaningful land cover statistics
        geometry_for_analysis = request.geometry
        actual_geometry = request.geometry

        if request.geometry.type == "Point":
            # Point geometry needs buffering to have area for analysis
            actual_geometry = request.geometry
            # We'll use buffered geometry for Earth Engine operations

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

            # Skip empty collections
            if count == 0:
                continue

            # Standardize bands to common names (red, green, blue, nir)
            standardized = collection.map(lambda img: GEEService.standardize_bands(img, source))
            collections.append(standardized)

            sources_info.append({
                "source": source,
                "image_count": count,
                "contribution": 0
            })

        # Check if we have any images
        if len(collections) == 0:
            raise HTTPException(
                status_code=404,
                detail="No satellite images found for the specified location and date range. Try a different location or expand the date range."
            )

        # Create composite
        composite = GEEService.create_composite(collections, method="median")

        # Classify using standardized band names
        # After standardization, all bands are: red, green, blue, nir
        # We use 'isro-resourcesat' as the source since it has these exact band names
        classification = LandCoverService.classify_ndvi_based(
            composite=composite,
            source="isro-resourcesat",
            classes=request.classes
        )

        # Calculate statistics
        # For Point geometry, create a buffer to have area for calculation
        if request.geometry.type == "Point":
            # Create buffered geometry for area calculation
            from app.models.requests import Geometry
            ee_point = ee.Geometry.Point(request.geometry.coordinates)
            buffered = ee_point.buffer(1000)  # 1km buffer
            # Get buffered polygon coordinates
            buffered_coords = buffered.coordinates().getInfo()
            geometry_for_stats = Geometry(type="Polygon", coordinates=buffered_coords)
        else:
            geometry_for_stats = request.geometry

        class_stats, total_area = LandCoverService.calculate_statistics(
            classification=classification,
            geometry=geometry_for_stats,
            classes=request.classes
        )

        # Generate map URL
        map_url = LandCoverService.get_classification_map_url(classification, request.classes)

        processing_time = int((time.time() - start_time) * 1000)

        # Calculate source contributions
        total_images = sum(s["image_count"] for s in sources_info)
        for source in sources_info:
            if total_images > 0:
                source["contribution"] = int((source["image_count"] / total_images) * 100)

        # Calculate land cover distribution (percentages only)
        land_cover_dist = {
            class_name: stats["percentage"] / 100.0
            for class_name, stats in class_stats.items()
        }

        return LandCoverAnalysisResponse(
            success=True,
            analysis_id=analysis_id,
            classification=class_stats,
            sources_used=sources_info,
            image_count=total_images,
            land_cover_distribution=land_cover_dist,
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


@router.post("/ndvi", response_model=NDVIAnalysisResponse)
async def analyze_ndvi(request: NDVIAnalysisRequest):
    """Calculate NDVI for a region"""

    start_time = time.time()

    try:
        # Create buffer if Point geometry
        if request.geometry.type == "Point":
            ee_point = ee.Geometry.Point(request.geometry.coordinates)
            ee_geometry = ee_point.buffer(request.buffer_km * 1000)
            geometry_for_stats = request.geometry
        else:
            ee_geometry = GEEService.geometry_to_ee(request.geometry)
            geometry_for_stats = request.geometry

        # Get collection
        collection = GEEService.get_collection(
            source=request.source,
            geometry=geometry_for_stats,
            date_range=request.date_range,
            cloud_cover_max=20
        )

        # Check if collection is empty
        image_count = collection.size().getInfo()
        if image_count == 0:
            raise HTTPException(
                status_code=404,
                detail="No satellite images found for the specified location and date range. Try a different location or expand the date range."
            )

        # Create composite
        composite = collection.median()

        # Calculate NDVI stats
        ndvi_stats = LandCoverService.calculate_ndvi_stats(
            composite=composite,
            source=request.source,
            geometry=geometry_for_stats
        )

        # Get time series (sample up to 10 images)
        time_series = []
        collection_list = collection.limit(10).toList(10)
        size = collection_list.size().getInfo()

        for i in range(size):
            image = ee.Image(collection_list.get(i))
            properties = image.getInfo().get('properties', {})

            timestamp = properties.get('system:time_start')
            if timestamp:
                from datetime import datetime
                dt = datetime.fromtimestamp(timestamp / 1000)
                date_str = format_to_dd_mm_yyyy(dt)

                # Calculate NDVI for this image
                ndvi_img = GEEService.calculate_ndvi(image, request.source)
                ndvi_mean = ndvi_img.reduceRegion(
                    reducer=ee.Reducer.mean(),
                    geometry=ee_geometry,
                    scale=30,
                    maxPixels=1e9,
                    bestEffort=True
                ).get('NDVI').getInfo()

                if ndvi_mean:
                    time_series.append(NDVITimeSeries(
                        date=date_str,
                        ndvi=round(ndvi_mean, 3)
                    ))

        # Determine vegetation health
        health = LandCoverService.get_vegetation_health(ndvi_stats["mean"])

        # Generate map URL
        ndvi_image = GEEService.calculate_ndvi(composite, request.source)
        vis_params = {
            'min': -0.2,
            'max': 1.0,
            'palette': ['brown', 'yellow', 'green', 'darkgreen']
        }
        map_url = GEEService.get_map_url(ndvi_image, vis_params)

        processing_time = int((time.time() - start_time) * 1000)

        return NDVIAnalysisResponse(
            success=True,
            statistics=ndvi_stats,
            time_series=sorted(time_series, key=lambda x: x.date),
            vegetation_health=health,
            image_count=image_count,
            map_url=map_url,
            processing_time_ms=processing_time
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/merge", response_model=MergeCompositeResponse)
async def merge_composite(request: MergeCompositeRequest):
    """Create composite by merging multiple satellite sources"""

    start_time = time.time()
    composite_id = f"comp_{int(time.time())}_{uuid.uuid4().hex[:8]}"

    try:
        collections = []
        sources_merged = {}

        for source in request.sources:
            collection = GEEService.get_collection(
                source=source,
                geometry=request.geometry,
                date_range=request.date_range,
                cloud_cover_max=20
            )

            # Standardize bands
            standardized = collection.map(lambda img: GEEService.standardize_bands(img, source))
            collections.append(standardized)

            count = standardized.size().getInfo()
            sources_merged[source] = count

        # Create composite
        composite = GEEService.create_composite(collections, method=request.merge_method)

        # Calculate statistics
        total_images = sum(sources_merged.values())

        # Get date coverage
        all_collections = collections[0]
        for coll in collections[1:]:
            all_collections = all_collections.merge(coll)

        # Generate map URL for RGB
        vis_params = {
            'bands': ['red', 'green', 'blue'],
            'min': 0,
            'max': 3000
        }
        map_url = GEEService.get_map_url(composite, vis_params)

        processing_time = int((time.time() - start_time) * 1000)

        return MergeCompositeResponse(
            success=True,
            composite_id=composite_id,
            sources_merged=sources_merged,
            total_images=total_images,
            date_coverage={
                "start": request.date_range.start,
                "end": request.date_range.end
            },
            map_tiles_url=map_url,
            statistics=CompositeStatistics(
                mean_cloud_cover=10.0,  # Approximate
                composite_method=request.merge_method,
                bands_included=request.bands
            ),
            download_url=f"/api/results/{composite_id}/download",
            processing_time_ms=processing_time
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare", response_model=CompareSourcesResponse)
async def compare_sources(request: CompareSourcesRequest):
    """Compare analysis results across different satellite sources"""

    start_time = time.time()
    comparison_id = f"cmp_{int(time.time())}_{uuid.uuid4().hex[:8]}"

    try:
        results = {}
        all_classifications = {}

        # Run analysis for each source
        for source in request.sources:
            collection = GEEService.get_collection(
                source=source,
                geometry=request.geometry,
                date_range=request.date_range,
                cloud_cover_max=20
            )

            image_count = collection.size().getInfo()

            # Skip if no images found
            if image_count == 0:
                results[source] = ComparisonResult(
                    classification=None,
                    quality_score=0.0,
                    image_count=0,
                    mean_cloud_cover=0.0
                )
                continue

            # Calculate mean cloud cover
            if source == "sentinel-2":
                cloud_prop = 'CLOUDY_PIXEL_PERCENTAGE'
            else:
                cloud_prop = 'CLOUD_COVER'

            mean_cloud = collection.aggregate_mean(cloud_prop).getInfo() or 0

            # Create composite and classify
            composite = collection.median()

            try:
                if request.analysis_type == "landcover":
                    classification = LandCoverService.classify_ndvi_based(
                        composite=composite,
                        source=source,
                        classes=["water", "vegetation", "urban", "barren"]
                    )

                    class_stats, _ = LandCoverService.calculate_statistics(
                        classification=classification,
                        geometry=request.geometry,
                        classes=["water", "vegetation", "urban", "barren"]
                    )

                    all_classifications[source] = class_stats

                    # Quality score based on source
                    quality_score = 0.9 if source == "sentinel-2" else (0.87 if source == "isro-resourcesat" else 0.85)

                    results[source] = ComparisonResult(
                        classification=class_stats,
                        quality_score=quality_score,
                        image_count=image_count,
                        mean_cloud_cover=round(mean_cloud, 2)
                    )
                else:
                    # NDVI comparison
                    ndvi_stats = LandCoverService.calculate_ndvi_stats(
                        composite=composite,
                        source=source,
                        geometry=request.geometry
                    )

                    # Quality score based on source
                    quality_score = 0.9 if source == "sentinel-2" else (0.87 if source == "isro-resourcesat" else 0.85)

                    results[source] = ComparisonResult(
                        classification=None,
                        quality_score=quality_score,
                        image_count=image_count,
                        mean_cloud_cover=round(mean_cloud, 2),
                        mean_ndvi=ndvi_stats["mean"]
                    )
            except Exception as e:
                # If classification fails for this source, add empty result
                print(f"Classification failed for {source}: {e}")
                results[source] = ComparisonResult(
                    classification=None,
                    quality_score=0.0,
                    image_count=image_count,
                    mean_cloud_cover=round(mean_cloud, 2)
                )

        # Compare classifications
        if len(all_classifications) >= 2:
            sources_list = list(all_classifications.keys())
            comparison = LandCoverService.compare_classifications(
                all_classifications[sources_list[0]],
                all_classifications[sources_list[1]]
            )

            # Determine recommendation
            recommendation = min(results.items(), key=lambda x: x[1].mean_cloud_cover)[0]

            summary = ComparisonSummary(
                agreement_percentage=comparison["agreement_percentage"],
                differences=comparison["differences"],
                recommendation=recommendation
            )
        else:
            summary = ComparisonSummary(
                agreement_percentage=100.0,
                differences={},
                recommendation=request.sources[0]
            )

        processing_time = int((time.time() - start_time) * 1000)

        return CompareSourcesResponse(
            success=True,
            comparison_id=comparison_id,
            comparison=results,
            comparison_summary=summary,
            processing_time_ms=processing_time
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
