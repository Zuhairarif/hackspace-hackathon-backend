# Setup Guide - Hyperspace Backend

## Prerequisites

- Python 3.9 or higher
- Google Account (for GEE access)
- Google Cloud Project (free tier is sufficient)
- Git
- Code editor (VS Code recommended)

---

## Step 1: Google Earth Engine Setup

### 1.1 Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "New Project"
3. Name it: `hyperspace-satellite-platform`
4. Note your Project ID (e.g., `hyperspace-satellite-123456`)

### 1.2 Enable Earth Engine API

1. In Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Earth Engine API"
3. Click "Enable"

### 1.3 Sign up for Earth Engine

1. Go to [https://earthengine.google.com/signup/](https://earthengine.google.com/signup/)
2. Sign up for a **non-commercial** project
3. Select "Unpaid usage"
4. Register your Cloud Project
5. Wait for approval (usually instant for non-commercial)

### 1.4 Verify Access

1. Go to [https://code.earthengine.google.com/](https://code.earthengine.google.com/)
2. You should see the Code Editor (confirms access)

---

## Step 2: Project Setup

### 2.1 Clone Repository

```bash
cd hyperspace-backend
```

### 2.2 Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate
```

### 2.3 Install Dependencies

Create `requirements.txt`:

```bash
fastapi==0.110.0
uvicorn[standard]==0.27.1
earthengine-api==0.1.394
numpy==1.26.4
pandas==2.2.0
geojson==3.1.0
pydantic==2.6.1
python-dotenv==1.0.1
httpx==0.26.0
python-multipart==0.0.9
```

Install:
```bash
pip install -r requirements.txt
```

---

## Step 3: Google Earth Engine Authentication

### 3.1 Authenticate (First Time)

```bash
# Install earthengine CLI
pip install earthengine-api

# Authenticate
earthengine authenticate

# Set your project
earthengine set_project hyperspace-satellite-123456
```

This will:
1. Open browser for OAuth2 flow
2. Ask you to grant permissions
3. Save credentials locally

### 3.2 Verify Authentication

Create `test_gee.py`:

```python
import ee

# Initialize Earth Engine
ee.Authenticate()
ee.Initialize(project='hyperspace-satellite-123456')

# Test query
collection = ee.ImageCollection('COPERNICUS/S2_SR') \
    .filterDate('2024-01-01', '2024-12-31') \
    .first()

print("✅ GEE Authentication successful!")
print(f"Sample image: {collection.get('system:id').getInfo()}")
```

Run:
```bash
python test_gee.py
```

---

## Step 4: Project Structure

Create the following structure:

```
hyperspace-backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app entry point
│   ├── config.py               # Configuration
│   ├── models/
│   │   ├── __init__.py
│   │   ├── requests.py         # Pydantic request models
│   │   └── responses.py        # Pydantic response models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── gee_service.py      # GEE integration
│   │   ├── landcover_service.py
│   │   └── merge_service.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health.py
│   │   ├── satellite.py
│   │   └── analysis.py
│   └── utils/
│       ├── __init__.py
│       └── validators.py
├── tests/
│   └── __init__.py
├── docs/
│   ├── approach-document.md
│   ├── 1-system-architecture.md
│   ├── 2-api-specification.md
│   └── 3-setup-guide.md
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

Create directories:
```bash
mkdir -p app/models app/services app/routes app/utils tests
```

Create `__init__.py` files:
```bash
# Windows PowerShell
New-Item app/__init__.py, app/models/__init__.py, app/services/__init__.py, app/routes/__init__.py, app/utils/__init__.py, tests/__init__.py

# macOS/Linux
touch app/__init__.py app/models/__init__.py app/services/__init__.py app/routes/__init__.py app/utils/__init__.py tests/__init__.py
```

---

## Step 5: Environment Configuration

Create `.env`:

```env
# Google Earth Engine
GEE_PROJECT_ID=hyperspace-satellite-123456
GEE_SERVICE_ACCOUNT=
GEE_PRIVATE_KEY_PATH=

# Application
APP_NAME=Hyperspace Backend
APP_VERSION=1.0.0
DEBUG=True
HOST=0.0.0.0
PORT=8000

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Rate Limiting
RATE_LIMIT_PER_HOUR=100

# Analysis Limits
MAX_AREA_KM2=10000
MAX_DATE_RANGE_DAYS=730
PROCESSING_TIMEOUT_SECONDS=120
```

Create `.gitignore`:

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Environment
.env
.env.local

# GEE Credentials
*.json
credentials/
key.json

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Testing
.pytest_cache/
.coverage
htmlcov/

# Build
dist/
build/
*.egg-info/
```

---

## Step 6: Create Core Files

### 6.1 `app/config.py`

```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Google Earth Engine
    GEE_PROJECT_ID: str

    # Application
    APP_NAME: str = "Hyperspace Backend"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]

    # Rate Limiting
    RATE_LIMIT_PER_HOUR: int = 100

    # Analysis Limits
    MAX_AREA_KM2: float = 10000.0
    MAX_DATE_RANGE_DAYS: int = 730
    PROCESSING_TIMEOUT_SECONDS: int = 120

    class Config:
        env_file = ".env"

settings = Settings()
```

### 6.2 `app/main.py` (Minimal)

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
import ee

# Initialize Earth Engine
ee.Initialize(project=settings.GEE_PROJECT_ID)

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Unified satellite data platform"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "operational"
    }

@app.get("/health")
def health_check():
    try:
        # Test GEE connection
        ee.Number(1).getInfo()
        gee_status = True
    except:
        gee_status = False

    return {
        "status": "healthy" if gee_status else "degraded",
        "gee_authenticated": gee_status
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
```

---

## Step 7: Run the Application

### 7.1 Update `.env` with your GCP Project ID

```env
GEE_PROJECT_ID=your-actual-project-id
```

### 7.2 Start the server

```bash
# Make sure virtual environment is activated
python -m app.main

# OR use uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 7.3 Test the API

Open browser: [http://localhost:8000/health](http://localhost:8000/health)

Expected response:
```json
{
  "status": "healthy",
  "gee_authenticated": true
}
```

Open API docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## Step 8: Verify Full Setup

Create `test_full_setup.py`:

```python
import requests
import json

BASE_URL = "http://localhost:8000"

# Test 1: Health check
print("Testing health endpoint...")
response = requests.get(f"{BASE_URL}/health")
print(f"✅ Health: {response.json()}")

# Test 2: Root
print("\nTesting root endpoint...")
response = requests.get(f"{BASE_URL}/")
print(f"✅ Root: {response.json()}")

# Test 3: API docs available
print("\nTesting API docs...")
response = requests.get(f"{BASE_URL}/docs")
print(f"✅ Docs available: {response.status_code == 200}")

print("\n🎉 All tests passed! Backend is ready.")
```

Run:
```bash
python test_full_setup.py
```

---

## Troubleshooting

### Issue: GEE Authentication Failed

**Solution:**
```bash
# Re-authenticate
earthengine authenticate --force

# Verify project
earthengine set_project your-project-id
```

### Issue: "Project not registered"

**Solution:**
1. Go to [https://code.earthengine.google.com/](https://code.earthengine.google.com/)
2. Click on "Assets" tab
3. Register a cloud project if prompted

### Issue: "Quota exceeded"

**Solution:**
- For hackathon, the free tier should be sufficient
- Ensure you selected "non-commercial" usage
- Check quotas at [https://console.cloud.google.com/apis/api/earthengine.googleapis.com/quotas](https://console.cloud.google.com/apis/api/earthengine.googleapis.com/quotas)

### Issue: Port 8000 already in use

**Solution:**
```bash
# Change port in .env
PORT=8001

# Or specify when running
uvicorn app.main:app --port 8001
```

### Issue: Module import errors

**Solution:**
```bash
# Ensure virtual environment is activated
# Windows
venv\Scripts\activate

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

## Next Steps

1. ✅ Backend running with GEE authenticated
2. 📝 Implement satellite query endpoints (see `4-implementation-plan.md`)
3. 📝 Implement land cover analysis
4. 🎨 Connect frontend
5. 🚀 Deploy for demo

---

## Quick Reference Commands

```bash
# Activate environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Run server
python -m app.main

# Run with auto-reload
uvicorn app.main:app --reload

# Install new package
pip install package-name
pip freeze > requirements.txt

# GEE authentication
earthengine authenticate
earthengine set_project PROJECT_ID
```

---

## Resources

- [Google Earth Engine Python API](https://developers.google.com/earth-engine/guides/python_install)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [GEE Data Catalog](https://developers.google.com/earth-engine/datasets/catalog)
- [Sentinel-2 User Guide](https://sentinel.esa.int/web/sentinel/user-guides/sentinel-2-msi)
