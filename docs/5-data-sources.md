# Data Sources - Hyperspace Platform

## Overview

This document details all satellite data sources available through Google Earth Engine for the Hyperspace platform.

---

## 1. Sentinel-2 (ESA/Copernicus)

### Overview
Sentinel-2 is a wide-swath, high-resolution, multi-spectral imaging mission supporting Copernicus Land Monitoring studies.

### Google Earth Engine Collection
- **Collection ID**: `COPERNICUS/S2_SR` (Surface Reflectance)
- **Alternative**: `COPERNICUS/S2` (Top of Atmosphere)

### Specifications
- **Spatial Resolution**: 10m, 20m, 60m (depends on band)
- **Temporal Resolution**: 5 days (with both satellites)
- **Swath Width**: 290 km
- **Spectral Bands**: 13 bands
- **Temporal Coverage**: 2015-06-23 to present
- **Provider**: European Space Agency (ESA)

### Band Information

| Band | Name | Wavelength (μm) | Resolution | Use Case |
|------|------|-----------------|------------|----------|
| B1 | Coastal aerosol | 0.443 | 60m | Atmospheric correction |
| B2 | Blue | 0.490 | 10m | Bathymetry, soil/vegetation |
| B3 | Green | 0.560 | 10m | Vegetation vigor |
| B4 | Red | 0.665 | 10m | Vegetation, chlorophyll |
| B5 | Red Edge 1 | 0.705 | 20m | Vegetation classification |
| B6 | Red Edge 2 | 0.740 | 20m | Vegetation classification |
| B7 | Red Edge 3 | 0.783 | 20m | Vegetation classification |
| B8 | NIR | 0.842 | 10m | Biomass, shorelines |
| B8A | Red Edge 4 | 0.865 | 20m | Vegetation classification |
| B9 | Water vapor | 0.945 | 60m | Atmospheric correction |
| B11 | SWIR 1 | 1.610 | 20m | Snow/ice/cloud discrimination |
| B12 | SWIR 2 | 2.190 | 20m | Snow/ice/cloud, soil moisture |
| QA60 | Cloud mask | - | 60m | Cloud detection |

### Best For
- High-resolution land cover mapping
- Vegetation monitoring (NDVI, EVI)
- Urban area analysis
- Water quality assessment
- Agricultural monitoring

### Code Example
```python
import ee

# Sentinel-2 Surface Reflectance
s2 = ee.ImageCollection('COPERNICUS/S2_SR') \
    .filterBounds(ee.Geometry.Point([77.5946, 12.9716])) \
    .filterDate('2024-01-01', '2024-12-31') \
    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))

# Get median composite
composite = s2.median()

# True color
rgb = composite.select(['B4', 'B3', 'B2'])

# NDVI
ndvi = composite.normalizedDifference(['B8', 'B4'])
```

---

## 2. Landsat 8 OLI/TIRS (USGS)

### Overview
Landsat 8 is the eighth satellite in the Landsat program, providing moderate-resolution imagery of Earth's surface.

### Google Earth Engine Collection
- **Collection ID**: `LANDSAT/LC08/C02/T1_L2` (Level-2, Collection 2)
- **Alternative**: `LANDSAT/LC08/C02/T1_TOA` (Top of Atmosphere)

### Specifications
- **Spatial Resolution**: 30m (multispectral), 15m (panchromatic)
- **Temporal Resolution**: 16 days
- **Swath Width**: 185 km
- **Spectral Bands**: 11 bands
- **Temporal Coverage**: 2013-04-11 to present
- **Provider**: USGS/NASA

### Band Information

| Band | Name | Wavelength (μm) | Resolution | Use Case |
|------|------|-----------------|------------|----------|
| SR_B1 | Coastal/Aerosol | 0.43-0.45 | 30m | Coastal studies |
| SR_B2 | Blue | 0.45-0.51 | 30m | Bathymetry, soil/vegetation |
| SR_B3 | Green | 0.53-0.59 | 30m | Vegetation vigor |
| SR_B4 | Red | 0.64-0.67 | 30m | Vegetation discrimination |
| SR_B5 | NIR | 0.85-0.88 | 30m | Biomass content |
| SR_B6 | SWIR 1 | 1.57-1.65 | 30m | Moisture content, cloud |
| SR_B7 | SWIR 2 | 2.11-2.29 | 30m | Improved moisture, cloud |
| B8 | Panchromatic | 0.50-0.68 | 15m | Image sharpening |
| B10 | Thermal IR 1 | 10.60-11.19 | 100m | Surface temperature |
| B11 | Thermal IR 2 | 11.50-12.51 | 100m | Surface temperature |

### Best For
- Long-term change detection (continuity with Landsat archive)
- Moderate resolution land cover
- Agricultural monitoring
- Water resource management
- Thermal analysis

### Code Example
```python
import ee

# Landsat 8 Surface Reflectance
l8 = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
    .filterBounds(ee.Geometry.Point([77.5946, 12.9716])) \
    .filterDate('2024-01-01', '2024-12-31') \
    .filter(ee.Filter.lt('CLOUD_COVER', 20))

# Apply scaling factors
def apply_scale_factors(image):
    optical = image.select('SR_B.').multiply(0.0000275).add(-0.2)
    thermal = image.select('ST_B.*').multiply(0.00341802).add(149.0)
    return image.addBands(optical, None, True).addBands(thermal, None, True)

l8 = l8.map(apply_scale_factors)

# NDVI
ndvi = l8.select(['SR_B5', 'SR_B4']).normalizedDifference()
```

---

## 3. Landsat 9 OLI-2/TIRS-2 (USGS)

### Overview
Landsat 9 is the latest in the Landsat series, providing data continuity with Landsat 8.

### Google Earth Engine Collection
- **Collection ID**: `LANDSAT/LC09/C02/T1_L2`

### Specifications
- **Spatial Resolution**: 30m (multispectral), 15m (panchromatic)
- **Temporal Resolution**: 16 days
- **Swath Width**: 185 km
- **Spectral Bands**: 11 bands (same as Landsat 8)
- **Temporal Coverage**: 2021-10-31 to present
- **Provider**: USGS/NASA

### Key Differences from Landsat 8
- Improved radiometric resolution (14-bit vs 12-bit)
- Better signal-to-noise ratio
- Improved calibration

### Best For
- Recent data (2021+)
- Combined with Landsat 8 for 8-day revisit
- Similar use cases as Landsat 8

---

## 4. ISRO Data (ResourceSat, Cartosat)

### Overview
Indian Space Research Organisation provides several satellite datasets, some available through GEE.

### Available Collections (Check GEE Catalog)

#### ResourceSat-2 LISS-III
- **Resolution**: 23.5m
- **Bands**: 4 (Green, Red, NIR, SWIR)
- **Coverage**: India and surroundings
- **Status**: Check GEE catalog for availability

#### Cartosat-1
- **Resolution**: 2.5m (panchromatic)
- **Use**: High-resolution DEM generation
- **Status**: Limited availability in GEE

### Code to Search ISRO Data
```python
import ee

# Search for ISRO datasets
datasets = ee.data.listAssets({'parent': 'projects/earthengine-public/assets'})

# Filter for ISRO
isro_datasets = [d for d in datasets if 'ISRO' in str(d) or 'ResourceSat' in str(d)]
print(isro_datasets)
```

### Note for Hackathon
ISRO data availability in GEE is limited. For the demo:
- Focus on Sentinel-2 and Landsat
- Mention ISRO as "future integration"
- Use Sentinel-2 for India coverage (excellent resolution)

---

## 5. Additional Useful Datasets

### MODIS (Terra/Aqua)
- **Collection ID**: `MODIS/006/MOD13A2` (NDVI)
- **Resolution**: 250m-1km
- **Revisit**: Daily
- **Best For**: Large-scale monitoring, daily coverage

### Sentinel-1 SAR
- **Collection ID**: `COPERNICUS/S1_GRD`
- **Type**: Synthetic Aperture Radar
- **Best For**: All-weather monitoring, flood detection

---

## Data Merging Strategy

### Why Merge Multiple Sources?

1. **Temporal Coverage**: Combined Sentinel-2 (5 days) + Landsat 8/9 (8 days combined)
2. **Gap Filling**: Cloud coverage in one source may be filled by another
3. **Resolution Balance**: Sentinel-2 (10m) for detail, Landsat (30m) for history
4. **Data Availability**: Landsat has 50+ years of data

### Merging Approach

```python
import ee

def merge_collections(geometry, date_range):
    """Merge Sentinel-2 and Landsat 8/9"""

    # Sentinel-2
    s2 = ee.ImageCollection('COPERNICUS/S2_SR') \
        .filterBounds(geometry) \
        .filterDate(date_range['start'], date_range['end']) \
        .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)) \
        .select(['B4', 'B3', 'B2', 'B8'], ['red', 'green', 'blue', 'nir'])

    # Landsat 8
    l8 = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
        .filterBounds(geometry) \
        .filterDate(date_range['start'], date_range['end']) \
        .filter(ee.Filter.lt('CLOUD_COVER', 20)) \
        .select(['SR_B4', 'SR_B3', 'SR_B2', 'SR_B5'], ['red', 'green', 'blue', 'nir'])

    # Harmonize (Landsat to Sentinel-2 scale)
    l8 = l8.map(lambda img: img.resample('bilinear'))

    # Merge
    merged = s2.merge(l8)

    # Create composite
    composite = merged.median()

    return composite
```

---

## Band Combinations for Analysis

### True Color (RGB)
- **Sentinel-2**: B4, B3, B2
- **Landsat 8/9**: SR_B4, SR_B3, SR_B2

### False Color (Vegetation)
- **Sentinel-2**: B8, B4, B3
- **Landsat 8/9**: SR_B5, SR_B4, SR_B3

### False Color (Urban)
- **Sentinel-2**: B12, B11, B4
- **Landsat 8/9**: SR_B7, SR_B6, SR_B4

### NDVI (Vegetation Index)
- **Formula**: (NIR - Red) / (NIR + Red)
- **Sentinel-2**: (B8 - B4) / (B8 + B4)
- **Landsat**: (SR_B5 - SR_B4) / (SR_B5 + SR_B4)

### NDWI (Water Index)
- **Formula**: (Green - NIR) / (Green + NIR)
- **Sentinel-2**: (B3 - B8) / (B3 + B8)

### NDBI (Built-up Index)
- **Formula**: (SWIR - NIR) / (SWIR + NIR)
- **Sentinel-2**: (B11 - B8) / (B11 + B8)

---

## Data Access Quotas

### Google Earth Engine Free Tier (Non-Commercial)

- **Compute**: Generous for hackathons
- **Storage**: 250 GB
- **API Calls**: High limit
- **Concurrent Tasks**: 3000

### Best Practices for Hackathon

1. **Use `.limit()` on collections** to avoid loading too many images
2. **Apply cloud filters** to reduce processing
3. **Use smaller geometries** for testing
4. **Cache results** when possible
5. **Use `.getInfo()` sparingly** (it's synchronous and slow)

---

## Data Quality Notes

### Cloud Cover
- Always filter by cloud cover percentage
- Sentinel-2: `CLOUDY_PIXEL_PERCENTAGE`
- Landsat: `CLOUD_COVER`
- Recommended threshold: < 20%

### Best Seasons (India)
- **Winter (Dec-Feb)**: Clear skies, minimal clouds
- **Monsoon (Jun-Sep)**: High cloud cover, challenging
- **Pre/Post-Monsoon**: Good balance

### Resolution Trade-offs
- **10m (Sentinel-2)**: Best detail, newer archive
- **30m (Landsat)**: Long history, good for change detection
- **250m+ (MODIS)**: Large scale, daily coverage

---

## Testing Coordinates

### Sample Locations for Demo

```python
# Bangalore, India (Mixed urban/vegetation)
bangalore = ee.Geometry.Point([77.5946, 12.9716])

# Bangalore bounding box
bangalore_box = ee.Geometry.Rectangle([77.4, 12.8, 77.8, 13.1])

# Agricultural area (Punjab)
punjab = ee.Geometry.Point([75.3412, 31.1471])

# Coastal area (Mumbai)
mumbai = ee.Geometry.Point([72.8777, 19.0760])

# Forest area (Western Ghats)
ghats = ee.Geometry.Point([75.5626, 13.3409])
```

---

## References

### Official Documentation
- [GEE Data Catalog](https://developers.google.com/earth-engine/datasets/catalog)
- [Sentinel-2 User Guide](https://sentinel.esa.int/web/sentinel/user-guides/sentinel-2-msi)
- [Landsat Missions](https://landsat.gsfc.nasa.gov/)
- [ISRO Bhuvan](https://bhuvan.nrsc.gov.in/)

### Python API Docs
- [GEE Python API](https://developers.google.com/earth-engine/guides/python_install)
- [Image Collection](https://developers.google.com/earth-engine/guides/ic_creating)
- [Reducers](https://developers.google.com/earth-engine/guides/reducers_intro)
