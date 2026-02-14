"""
Test script to verify setup

Run this after installation to verify everything works
"""

import sys

print("=" * 50)
print("Testing Hyperspace Backend Setup")
print("=" * 50)

# Test 1: Python version
print("\n1. Checking Python version...")
print(f"   Python {sys.version}")
if sys.version_info >= (3, 9):
    print("   ✅ Python version OK")
else:
    print("   ❌ Python 3.9+ required")
    sys.exit(1)

# Test 2: Import dependencies
print("\n2. Checking dependencies...")
try:
    import fastapi
    import uvicorn
    import ee
    import numpy
    import pandas
    import geojson
    import pydantic
    print("   ✅ All dependencies installed")
except ImportError as e:
    print(f"   ❌ Missing dependency: {e}")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

# Test 3: Earth Engine authentication
print("\n3. Checking Earth Engine authentication...")
try:
    from app.config import settings
    ee.Initialize(project=settings.GEE_PROJECT_ID)

    # Test with a simple operation
    result = ee.Number(1).getInfo()
    print(f"   ✅ GEE authenticated with project: {settings.GEE_PROJECT_ID}")
except Exception as e:
    print(f"   ❌ GEE authentication failed: {e}")
    print("   Run: earthengine authenticate")
    print("   Then: earthengine set_project YOUR_PROJECT_ID")
    sys.exit(1)

# Test 4: Configuration
print("\n4. Checking configuration...")
try:
    from app.config import settings
    print(f"   App Name: {settings.APP_NAME}")
    print(f"   Version: {settings.APP_VERSION}")
    print(f"   GEE Project: {settings.GEE_PROJECT_ID}")
    print(f"   Port: {settings.PORT}")
    print("   ✅ Configuration loaded")
except Exception as e:
    print(f"   ❌ Configuration error: {e}")
    sys.exit(1)

# Test 5: Test GEE query
print("\n5. Testing GEE data access...")
try:
    # Query a single Sentinel-2 image
    collection = ee.ImageCollection('COPERNICUS/S2_SR') \
        .filterBounds(ee.Geometry.Point([77.5946, 12.9716])) \
        .filterDate('2024-01-01', '2024-12-31') \
        .limit(1)

    count = collection.size().getInfo()
    print(f"   Found {count} Sentinel-2 image(s)")
    print("   ✅ GEE data access working")
except Exception as e:
    print(f"   ❌ GEE query failed: {e}")
    sys.exit(1)

print("\n" + "=" * 50)
print("✅ All tests passed! Backend is ready.")
print("=" * 50)
print("\nNext steps:")
print("1. Run the server: python run.py")
print("2. Open docs: http://localhost:8000/docs")
print("3. Test health endpoint: http://localhost:8000/health")
print("\n")
