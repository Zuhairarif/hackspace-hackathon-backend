# Hyperspace Backend - Approach Document

## Project Overview

**Hyperspace** is a unified satellite data platform that merges data from multiple satellite sources (Sentinel-2, Landsat 8/9, and ISRO satellites) through Google Earth Engine (GEE) for land cover classification, vegetation analysis, and multi-source comparison.

## Hackathon Context

- **Timeline**: 24-48 hours
- **Goal**: Functional MVP with real satellite data
- **Tech Stack**: Python + FastAPI + Google Earth Engine
- **Key Feature**: Multi-source satellite data comparison and unified analysis

## Core Value Proposition

1. **Unified Access**: Single API to query Sentinel-2, Landsat, and ISRO data
2. **Data Merging**: Combine multiple sources for better coverage and gap-filling
3. **Land Cover Analysis**: Automated classification (water, vegetation, urban, barren)
4. **Source Comparison**: Compare results across different satellite sources
5. **Real-time Processing**: On-demand analysis via GEE cloud computing

## Architecture Summary

```
Frontend → FastAPI Backend → Google Earth Engine → [Sentinel-2, Landsat-8/9, ISRO]
```

## Key Features

### Phase 1 (MVP - First 24 hours)
1. ✅ GEE authentication and initialization
2. ✅ Health check endpoint
3. 📝 Satellite data query endpoint (multi-source)
4. 📝 Basic land cover classification
5. 📝 NDVI calculation
6. 📝 Multi-source comparison

### Phase 2 (Enhancement - Next 24 hours)
1. 📝 Advanced classification algorithms
2. 📝 Time-series analysis
3. 📝 Change detection
4. 📝 Map tile generation for visualization
5. 📝 Export results (GeoJSON, statistics)

## Data Sources

### 1. Sentinel-2 (ESA/Copernicus)
- **Resolution**: 10m (multispectral)
- **Revisit**: 5 days
- **Strengths**: High resolution, free and open
- **Collection**: `COPERNICUS/S2_SR`

### 2. Landsat 8/9 (USGS/NASA)
- **Resolution**: 30m (multispectral)
- **Revisit**: 16 days (8 days combined)
- **Strengths**: 50+ year archive, thermal bands
- **Collections**: `LANDSAT/LC08/C02/T1_L2`, `LANDSAT/LC09/C02/T1_L2`

### 3. ISRO Satellites
- **ResourceSat**: 23.5m resolution
- **Cartosat**: 2.5m resolution
- **Note**: Limited availability in GEE; will search and integrate if available

## API Endpoints (Final)

1. `GET /health` - Service health
2. `POST /api/satellite/query` - Query satellite images
3. `POST /api/analysis/landcover` - Land cover classification
4. `POST /api/analysis/ndvi` - Vegetation index
5. `POST /api/analysis/compare` - **Compare across sources**
6. `POST /api/merge/composite` - Create merged composite
7. `GET /api/data/sources` - List available sources
8. `GET /api/results/{id}/geojson` - Get analysis results

## Multi-Source Comparison Strategy

### Comparison Types

1. **Resolution Comparison**
   - Compare classification results from 10m (Sentinel) vs 30m (Landsat)
   - Visualize difference in detail

2. **Temporal Comparison**
   - Landsat: Historical data (1980s-present)
   - Sentinel-2: Recent data (2015-present)

3. **Spectral Comparison**
   - Different band combinations
   - Compare NDVI, NDWI across sources

4. **Quality Metrics**
   - Cloud cover
   - Image quality
   - Data availability

### Comparison Endpoint Design

```json
POST /api/analysis/compare
{
  "geometry": {...},
  "date_range": {...},
  "sources": ["sentinel-2", "landsat-8"],
  "analysis_type": "landcover",
  "comparison_metrics": ["accuracy", "resolution", "availability"]
}

Response:
{
  "comparison_id": "comp_xxx",
  "results": {
    "sentinel-2": {
      "classification": {...},
      "quality_score": 0.92,
      "image_count": 12,
      "mean_cloud_cover": 5.2
    },
    "landsat-8": {
      "classification": {...},
      "quality_score": 0.85,
      "image_count": 6,
      "mean_cloud_cover": 8.5
    }
  },
  "comparison_summary": {
    "agreement_percentage": 87.5,
    "differences": {
      "urban": 2.3,
      "vegetation": -1.8
    },
    "recommendation": "sentinel-2"
  }
}
```

## Technical Implementation

### Stack
- **Backend**: FastAPI (Python 3.9+)
- **GEE**: earthengine-api
- **Data Processing**: numpy, pandas
- **Validation**: pydantic
- **Server**: uvicorn

### Project Structure
```
hyperspace-backend/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── models/          # Pydantic models
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic
│   │   ├── gee_service.py
│   │   ├── landcover_service.py
│   │   ├── comparison_service.py
│   │   └── merge_service.py
│   └── utils/
├── docs/                # Documentation
├── tests/
└── requirements.txt
```

## Success Criteria

### Functional
- ✅ Query data from Sentinel-2
- ✅ Query data from Landsat 8/9
- ⏳ Query data from ISRO (if available)
- ⏳ Perform land cover classification
- ⏳ Compare results across sources
- ⏳ Generate statistics and visualizations

### Non-Functional
- Response time < 30 seconds for analysis
- Support areas up to 10,000 km²
- Handle 100 requests/hour
- Clear error messages

## Risk Mitigation

### Risk 1: ISRO Data Availability
- **Mitigation**: Focus on Sentinel + Landsat; mention ISRO as future
- **Alternative**: Use Sentinel-2 for India coverage (excellent)

### Risk 2: GEE Processing Timeout
- **Mitigation**: Limit area size, use efficient reducers
- **Timeout**: 120 seconds max

### Risk 3: Complex Classification
- **Mitigation**: Start with simple NDVI-based classification
- **Enhancement**: Add ML-based classification if time permits

## Demo Flow

1. **Introduction** (2 min)
   - Problem: Fragmented satellite data access
   - Solution: Unified platform with comparison

2. **Live Demo** (5 min)
   - Query satellite data from multiple sources
   - Run land cover classification
   - Compare Sentinel vs Landsat results
   - Show statistics and visualizations

3. **Technical Highlights** (2 min)
   - Real GEE integration
   - Multi-source data merging
   - Automated analysis

4. **Future Scope** (1 min)
   - Advanced ML classification
   - Time-series change detection
   - Mobile app
   - More satellite sources

## Development Priorities

### Day 1 (0-24 hours)
- [x] GEE setup and authentication
- [ ] Satellite query endpoint (all sources)
- [ ] Basic land cover classification
- [ ] Statistics calculation

### Day 2 (24-48 hours)
- [ ] Comparison endpoint
- [ ] Multi-source merging
- [ ] Map visualization
- [ ] Frontend integration
- [ ] Testing and polish

## References

- [System Architecture](./1-system-architecture.md)
- [API Specification](./2-api-specification.md)
- [Setup Guide](./3-setup-guide.md)
- [Implementation Plan](./4-implementation-plan.md)
- [Data Sources](./5-data-sources.md)

---

**Document Status**: Complete
**Last Updated**: 2026-02-07
**Author**: Hyperspace Team
