# Hyperspace Backend

Unified satellite data platform merging Sentinel-2 and Landsat data for land cover analysis.

## Quick Start

### 1. Install Dependencies

```bash
# Activate virtual environment
venv\Scripts\activate  # Windows

# Install packages
pip install -r requirements.txt
```

### 2. Authenticate Google Earth Engine

```bash
earthengine authenticate
earthengine set_project quiz-craft-483912
```

### 3. Test Setup

```bash
python test_setup.py
```

### 4. Run Server

```bash
python run.py
```

Server will start at: http://localhost:8000

## API Documentation

- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## Key Endpoints

### Query Satellite Data
```bash
POST /api/satellite/query
```

### Land Cover Classification
```bash
POST /api/analysis/landcover
```

### NDVI Analysis
```bash
POST /api/analysis/ndvi
```

### Compare Sources
```bash
POST /api/analysis/compare
```

### Available Data Sources
```bash
GET /api/satellite/sources
```

## Date Format

All dates use **DD-MM-YYYY** format (e.g., `07-02-2026`)

## Example Request

```json
{
  "sources": ["sentinel-2", "landsat-8"],
  "geometry": {
    "type": "Point",
    "coordinates": [77.5946, 12.9716]
  },
  "date_range": {
    "start": "01-01-2024",
    "end": "31-12-2024"
  },
  "cloud_cover_max": 20,
  "limit": 10
}
```

## Features

- ✅ Multi-source satellite data (Sentinel-2, Landsat 8/9)
- ✅ Land cover classification (water, vegetation, urban, barren)
- ✅ NDVI vegetation analysis
- ✅ Source comparison
- ✅ Data merging and compositing
- ✅ Real-time processing via Google Earth Engine

## Tech Stack

- FastAPI
- Google Earth Engine
- Python 3.13
- Pydantic for validation
- Uvicorn server

## Project Structure

```
hyperspace-backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── config.py            # Configuration
│   ├── models/              # Pydantic models
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   └── utils/               # Utilities
├── docs/                    # Documentation
├── tests/                   # Tests
├── .env                     # Environment variables
├── requirements.txt         # Dependencies
├── run.py                   # Run script
└── test_setup.py           # Setup verification
```

## Environment Variables

See `.env` file for configuration options.

## Support

For issues or questions, check the `/docs` endpoint or documentation in `docs/` folder.
