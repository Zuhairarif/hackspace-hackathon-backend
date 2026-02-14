# API Specification - Hyperspace Backend

## Base URL
```
Development: http://localhost:8000/api
Production: https://api.hyperspace.dev/api
```

## API Endpoints

### 1. Health Check

#### `GET /health`
Check if the service is running and GEE is authenticated.

**Response:**
```json
{
  "status": "healthy",
  "gee_authenticated": true,
  "timestamp": "2026-02-07T10:30:00Z"
}
```

---

### 2. Satellite Data Query

#### `POST /satellite/query`
Query satellite imagery from specified sources.

**Request Body:**
```json
{
  "sources": ["sentinel-2", "landsat-8"],
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[lon1, lat1], [lon2, lat2], [lon3, lat3], [lon4, lat4], [lon1, lat1]]]
  },
  "date_range": {
    "start": "2024-01-01",
    "end": "2024-12-31"
  },
  "cloud_cover_max": 20,
  "limit": 10
}
```

**Response:**
```json
{
  "success": true,
  "results": [
    {
      "source": "sentinel-2",
      "image_id": "COPERNICUS/S2_SR/20240515T054701_20240515T055850_T43PGP",
      "date": "2024-05-15",
      "cloud_cover": 5.2,
      "bounds": {
        "type": "Polygon",
        "coordinates": [...]
      },
      "bands": ["B2", "B3", "B4", "B8"],
      "resolution": "10m"
    }
  ],
  "count": 15,
  "processing_time_ms": 2340
}
```

**Status Codes:**
- 200: Success
- 400: Invalid geometry or date range
- 500: GEE query failed

---

### 3. Land Cover Classification

#### `POST /analysis/landcover`
Perform land cover classification on a region using multiple satellite sources.

**Request Body:**
```json
{
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[77.5, 12.9], [77.6, 12.9], [77.6, 13.0], [77.5, 13.0], [77.5, 12.9]]]
  },
  "date_range": {
    "start": "2024-06-01",
    "end": "2024-08-31"
  },
  "sources": ["sentinel-2", "landsat-8"],
  "classification_method": "supervised",
  "classes": ["water", "vegetation", "urban", "barren"]
}
```

**Response:**
```json
{
  "success": true,
  "analysis_id": "lc_20260207_1234567",
  "classification": {
    "water": {
      "area_km2": 12.45,
      "percentage": 15.2,
      "color": "#0000FF"
    },
    "vegetation": {
      "area_km2": 45.67,
      "percentage": 55.8,
      "color": "#00FF00"
    },
    "urban": {
      "area_km2": 18.23,
      "percentage": 22.3,
      "color": "#FF0000"
    },
    "barren": {
      "area_km2": 5.48,
      "percentage": 6.7,
      "color": "#FFFF00"
    }
  },
  "sources_used": [
    {
      "source": "sentinel-2",
      "image_count": 8,
      "contribution": 60
    },
    {
      "source": "landsat-8",
      "image_count": 3,
      "contribution": 40
    }
  ],
  "metadata": {
    "total_area_km2": 81.83,
    "resolution": "10m",
    "method": "supervised",
    "confidence": 0.87
  },
  "map_tiles_url": "https://earthengine.googleapis.com/v1/{z}/{x}/{y}?token=...",
  "geojson_url": "/api/results/lc_20260207_1234567/geojson",
  "processing_time_ms": 28450
}
```

**Status Codes:**
- 200: Success
- 400: Invalid parameters
- 408: Processing timeout
- 500: Analysis failed

---

### 4. NDVI Analysis

#### `POST /analysis/ndvi`
Calculate Normalized Difference Vegetation Index for a region.

**Request Body:**
```json
{
  "geometry": {
    "type": "Point",
    "coordinates": [77.5946, 12.9716]
  },
  "buffer_km": 5,
  "date_range": {
    "start": "2024-01-01",
    "end": "2024-12-31"
  },
  "source": "sentinel-2"
}
```

**Response:**
```json
{
  "success": true,
  "ndvi": {
    "mean": 0.67,
    "min": 0.12,
    "max": 0.89,
    "std_dev": 0.15
  },
  "time_series": [
    {"date": "2024-01-15", "ndvi": 0.58},
    {"date": "2024-02-20", "ndvi": 0.62},
    {"date": "2024-03-18", "ndvi": 0.71}
  ],
  "vegetation_health": "healthy",
  "map_url": "https://earthengine.googleapis.com/...",
  "processing_time_ms": 4520
}
```

---

### 5. Multi-Source Data Merge

#### `POST /merge/composite`
Create a composite image by merging multiple satellite sources.

**Request Body:**
```json
{
  "geometry": {
    "type": "Polygon",
    "coordinates": [[[lon1, lat1], [lon2, lat2], [lon3, lat3], [lon4, lat4], [lon1, lat1]]]
  },
  "date_range": {
    "start": "2024-08-01",
    "end": "2024-08-31"
  },
  "sources": ["sentinel-2", "landsat-8", "landsat-9"],
  "merge_method": "median",
  "bands": ["red", "green", "blue", "nir"],
  "cloud_mask": true
}
```

**Response:**
```json
{
  "success": true,
  "composite_id": "comp_20260207_9876543",
  "sources_merged": {
    "sentinel-2": 12,
    "landsat-8": 5,
    "landsat-9": 3
  },
  "total_images": 20,
  "date_coverage": {
    "start": "2024-08-02",
    "end": "2024-08-30"
  },
  "map_tiles_url": "https://earthengine.googleapis.com/v1/{z}/{x}/{y}?token=...",
  "statistics": {
    "mean_cloud_cover": 8.5,
    "composite_method": "median",
    "bands_included": ["B4", "B3", "B2", "B8"]
  },
  "download_url": "/api/results/comp_20260207_9876543/download",
  "processing_time_ms": 35200
}
```

---

### 6. Available Data Sources

#### `GET /data/sources`
List all available satellite data sources and their metadata.

**Response:**
```json
{
  "sources": [
    {
      "id": "sentinel-2",
      "name": "Sentinel-2 MSI",
      "provider": "ESA/Copernicus",
      "collection_id": "COPERNICUS/S2_SR",
      "resolution": "10m-60m",
      "bands": ["B1", "B2", "B3", "B4", "B5", "B6", "B7", "B8", "B8A", "B9", "B11", "B12"],
      "temporal_coverage": "2015-06-23 to present",
      "revisit_days": 5,
      "available": true
    },
    {
      "id": "landsat-8",
      "name": "Landsat 8 OLI/TIRS",
      "provider": "USGS",
      "collection_id": "LANDSAT/LC08/C02/T1_L2",
      "resolution": "30m",
      "bands": ["SR_B1", "SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"],
      "temporal_coverage": "2013-04-11 to present",
      "revisit_days": 16,
      "available": true
    },
    {
      "id": "landsat-9",
      "name": "Landsat 9 OLI/TIRS",
      "provider": "USGS",
      "collection_id": "LANDSAT/LC09/C02/T1_L2",
      "resolution": "30m",
      "bands": ["SR_B1", "SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"],
      "temporal_coverage": "2021-10-31 to present",
      "revisit_days": 16,
      "available": true
    }
  ]
}
```

---

### 7. Result Retrieval

#### `GET /results/{analysis_id}/geojson`
Get the GeoJSON result of a completed analysis.

**Response:**
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "properties": {
        "class": "water",
        "area_km2": 12.45,
        "confidence": 0.92
      },
      "geometry": {
        "type": "Polygon",
        "coordinates": [...]
      }
    }
  ]
}
```

---

## Error Response Format

All errors follow this structure:

```json
{
  "success": false,
  "error": {
    "code": "INVALID_GEOMETRY",
    "message": "The provided geometry is invalid or outside valid bounds",
    "details": {
      "provided": {...},
      "requirement": "Coordinates must be within [-180, 180] for longitude and [-90, 90] for latitude"
    }
  },
  "timestamp": "2026-02-07T10:30:00Z"
}
```

### Error Codes
- `INVALID_GEOMETRY`: Invalid GeoJSON geometry
- `INVALID_DATE_RANGE`: Invalid date range
- `GEE_AUTH_FAILED`: GEE authentication failure
- `NO_DATA_AVAILABLE`: No satellite data available for parameters
- `PROCESSING_TIMEOUT`: Analysis took too long
- `RATE_LIMIT_EXCEEDED`: Too many requests
- `INTERNAL_ERROR`: Server error

---

## Rate Limiting

- **Rate**: 100 requests per hour per IP
- **Header**: `X-RateLimit-Remaining`, `X-RateLimit-Reset`

---

## CORS

Frontend domains must be whitelisted. Development allows `http://localhost:3000`.

---

## Authentication (Future)

For production, implement API keys:

```
Authorization: Bearer YOUR_API_KEY
```

## Request Validation Rules

### Geometry
- Must be valid GeoJSON (Point, Polygon, MultiPolygon)
- Coordinates: longitude [-180, 180], latitude [-90, 90]
- Polygon area: max 10,000 km²

### Date Range
- Format: YYYY-MM-DD
- Max range: 2 years
- Start date must be before end date
- Cannot be future dates

### Cloud Cover
- Range: 0-100
- Default: 20

### Sources
- Must be from available sources list
- At least one source required
- Max 3 sources per request
