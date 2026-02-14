# System Architecture - Hyperspace Satellite Data Platform

## Overview
Hyperspace is a unified satellite data platform that merges multi-source satellite imagery (Sentinel, Landsat, ISRO) through Google Earth Engine for land cover classification and analysis.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React/Vue)                     │
│              Map Visualization + Controls                     │
└────────────────────────┬────────────────────────────────────┘
                         │ REST API
┌────────────────────────▼────────────────────────────────────┐
│                  Backend (FastAPI/Flask)                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            API Layer (Routes)                         │  │
│  │  - /api/satellite/query                               │  │
│  │  - /api/analysis/landcover                            │  │
│  │  - /api/data/sources                                  │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                        │
│  ┌──────────────────▼───────────────────────────────────┐  │
│  │         Service Layer (Business Logic)               │  │
│  │  - SatelliteQueryService                             │  │
│  │  - LandCoverAnalysisService                          │  │
│  │  - DataMergeService                                  │  │
│  └──────────────────┬───────────────────────────────────┘  │
│                     │                                        │
│  ┌──────────────────▼───────────────────────────────────┐  │
│  │         Google Earth Engine Integration              │  │
│  │  - ee.Authenticate() / ee.Initialize()               │  │
│  │  - ImageCollection queries                           │  │
│  │  - Data processing & analysis                        │  │
│  └──────────────────┬───────────────────────────────────┘  │
└────────────────────────────────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────────┐
│            Google Earth Engine (GEE)                         │
│                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   Sentinel   │  │   Landsat    │  │  ISRO/Others │      │
│  │   -1, -2     │  │   5, 7, 8, 9 │  │  ResourceSat │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└──────────────────────────────────────────────────────────────┘
```

## Technology Stack

### Backend Core
- **Framework**: FastAPI (recommended) or Flask
- **Language**: Python 3.9+
- **API Style**: RESTful

### Key Libraries
- **earthengine-api**: Google Earth Engine Python API
- **numpy**: Numerical operations on raster data
- **pandas**: Data manipulation
- **geojson**: GeoJSON handling
- **pydantic**: Data validation (FastAPI)
- **uvicorn**: ASGI server (FastAPI)

### Authentication & Security
- **GEE Authentication**: OAuth2 flow via `ee.Authenticate()`
- **API Security**: CORS middleware, rate limiting
- **Environment Variables**: `.env` for credentials

## Core Components

### 1. API Layer
- **Purpose**: Handle HTTP requests, validation, responses
- **Responsibilities**:
  - Request validation
  - Response formatting
  - Error handling
  - CORS management

### 2. Service Layer
- **Purpose**: Business logic and orchestration
- **Services**:
  - **SatelliteQueryService**: Query multiple satellite sources
  - **LandCoverAnalysisService**: Perform land cover classification
  - **DataMergeService**: Merge data from multiple sources
  - **ImageProcessingService**: Process and enhance imagery

### 3. GEE Integration Layer
- **Purpose**: Interface with Google Earth Engine
- **Responsibilities**:
  - Authentication management
  - ImageCollection filtering
  - Analysis computation
  - Result export

## Data Flow

### Query Flow (Land Cover Classification)
```
1. User Request
   ↓
2. API Endpoint (/api/analysis/landcover)
   ↓
3. Validate request (coordinates, date range, sources)
   ↓
4. LandCoverAnalysisService
   ↓
5. Query GEE ImageCollections (Sentinel-2, Landsat-8, etc.)
   ↓
6. Apply filters (date, bounds, cloud cover)
   ↓
7. Merge/composite images from multiple sources
   ↓
8. Run land cover classification (supervised/unsupervised)
   ↓
9. Process results (statistics, GeoJSON)
   ↓
10. Return to client (map tiles, statistics, metadata)
```

## Satellite Data Sources (via GEE)

### Sentinel-2 (ESA)
- **Collection ID**: `COPERNICUS/S2_SR`
- **Resolution**: 10m, 20m, 60m bands
- **Revisit**: 5 days
- **Use Case**: High-resolution land cover

### Landsat 8/9 (USGS)
- **Collection ID**: `LANDSAT/LC08/C02/T1_L2`
- **Resolution**: 30m (multispectral)
- **Revisit**: 16 days
- **Use Case**: Long-term change detection

### ISRO ResourceSat (via GEE)
- **Collection ID**: Search GEE for ISRO data availability
- **Use Case**: Regional coverage (India focus)

## Key Features for Hackathon MVP

### Phase 1 (Core - 24 hours)
1. **GEE Authentication Setup**
2. **Single satellite query endpoint** (Sentinel-2)
3. **Basic land cover classification** (NDVI-based)
4. **Return GeoJSON/statistics**

### Phase 2 (Enhancement - Next 24 hours)
1. **Multi-source data merging** (Sentinel + Landsat)
2. **Advanced classification** (supervised ML)
3. **Comparison/change detection**
4. **Visualization tile generation**

## Scalability Considerations

### Current (Hackathon)
- Synchronous API calls
- Direct GEE computation
- Single server instance

### Future (Production)
- Async task queue (Celery/Redis)
- Caching layer (Redis)
- Pre-computed regions
- Load balancing

## Security & Authentication

### GEE Authentication
```python
import ee

# Service account (recommended for production)
service_account = 'your-sa@project.iam.gserviceaccount.com'
credentials = ee.ServiceAccountCredentials(service_account, 'key.json')
ee.Initialize(credentials)

# OR User authentication (for hackathon)
ee.Authenticate()
ee.Initialize(project='your-gcp-project')
```

### API Security
- CORS whitelist for frontend domain
- Rate limiting: 100 requests/hour per IP
- Input validation via Pydantic models

## Error Handling Strategy

```python
# Error types
- 400: Invalid input (coordinates, dates)
- 401: GEE authentication failed
- 429: Rate limit exceeded
- 500: GEE computation timeout
- 503: GEE service unavailable
```

## Performance Targets (MVP)

- **Simple query**: < 5 seconds
- **Land cover analysis**: < 30 seconds
- **Multi-source merge**: < 45 seconds

## References
- [Google Earth Engine Python API](https://developers.google.com/earth-engine/guides/python_install)
- [GEE Authentication Guide](https://developers.google.com/earth-engine/guides/auth)
- [GEE Data Catalog](https://developers.google.com/earth-engine/datasets)
