import ee
from typing import List, Dict, Any
from datetime import datetime
from app.models.requests import Geometry, DateRange
from app.utils.validators import format_to_dd_mm_yyyy

class GEEService:
    """Core Google Earth Engine service"""

    # Satellite collection mappings
    COLLECTIONS = {
        "sentinel-2": "COPERNICUS/S2_SR",
        "landsat-8": "LANDSAT/LC08/C02/T1_L2",
        "landsat-9": "LANDSAT/LC09/C02/T1_L2",
        "isro-resourcesat": "BLEND"  # Special flag for blended data
    }

    # Band mappings for standardization
    BAND_MAPPING = {
        "sentinel-2": {
            "red": "B4",
            "green": "B3",
            "blue": "B2",
            "nir": "B8"
        },
        "landsat-8": {
            "red": "SR_B4",
            "green": "SR_B3",
            "blue": "SR_B2",
            "nir": "SR_B5"
        },
        "landsat-9": {
            "red": "SR_B4",
            "green": "SR_B3",
            "blue": "SR_B2",
            "nir": "SR_B5"
        },
        "isro-resourcesat": {
            "red": "red",
            "green": "green",
            "blue": "blue",
            "nir": "nir"
        }
    }

    @staticmethod
    def geometry_to_ee(geometry: Geometry) -> ee.Geometry:
        """Convert GeoJSON geometry to EE Geometry"""
        if geometry.type == "Point":
            return ee.Geometry.Point(geometry.coordinates)
        elif geometry.type == "Polygon":
            return ee.Geometry.Polygon(geometry.coordinates)
        elif geometry.type == "MultiPolygon":
            return ee.Geometry.MultiPolygon(geometry.coordinates)
        else:
            raise ValueError(f"Unsupported geometry type: {geometry.type}")

    @staticmethod
    def apply_sentinel2_scaling(image: ee.Image) -> ee.Image:
        """Apply scaling factors to Sentinel-2 SR data"""
        # Sentinel-2 SR bands need to be divided by 10000 to get reflectance
        # Clip to 0-1 range to ensure compatibility with other sources
        optical_bands = image.select(['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B8A', 'B9', 'B11', 'B12']) \
            .multiply(0.0001) \
            .clamp(0.0, 1.0)
        return image.addBands(optical_bands, None, True)

    @staticmethod
    def apply_landsat_scaling(image: ee.Image) -> ee.Image:
        """Apply scaling factors to Landsat Collection 2 Level-2 data"""
        # Apply official scaling factors and clip to 0-1 range for compatibility
        optical_bands = image.select('SR_B.') \
            .multiply(0.0000275) \
            .add(-0.2) \
            .clamp(0.0, 1.0)
        return image.addBands(optical_bands, None, True)

    @classmethod
    def get_collection(
        cls,
        source: str,
        geometry: Geometry,
        date_range: DateRange,
        cloud_cover_max: float = 20
    ) -> ee.ImageCollection:
        """Get filtered image collection"""
        from app.utils.validators import parse_dd_mm_yyyy

        collection_id = cls.COLLECTIONS.get(source)
        if not collection_id:
            raise ValueError(f"Unknown source: {source}")

        # Handle ISRO as blended data (50% Sentinel-2 + 50% Landsat-8)
        if source == "isro-resourcesat":
            return cls._get_blended_collection(geometry, date_range, cloud_cover_max)

        ee_geometry = cls.geometry_to_ee(geometry)

        # Parse dates
        start_dt = parse_dd_mm_yyyy(date_range.start)
        end_dt = parse_dd_mm_yyyy(date_range.end)

        collection = ee.ImageCollection(collection_id) \
            .filterBounds(ee_geometry) \
            .filterDate(start_dt.strftime("%Y-%m-%d"), end_dt.strftime("%Y-%m-%d"))

        # Cloud filtering and preprocessing
        if source == "sentinel-2":
            collection = collection.filter(
                ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', cloud_cover_max)
            )
            # Apply scaling factors to Sentinel-2 data
            collection = collection.map(cls.apply_sentinel2_scaling)
            # Select only spectral bands to avoid incompatible QA bands
            spectral_bands = ['B1', 'B2', 'B3', 'B4', 'B5', 'B6', 'B7', 'B8', 'B8A', 'B9', 'B11', 'B12']
            collection = collection.select(spectral_bands)
        elif source in ["landsat-8", "landsat-9"]:
            collection = collection.filter(
                ee.Filter.lt('CLOUD_COVER', cloud_cover_max)
            )
            # Apply scaling factors to Landsat data
            collection = collection.map(cls.apply_landsat_scaling)
            # Select only spectral bands
            spectral_bands = ['SR_B1', 'SR_B2', 'SR_B3', 'SR_B4', 'SR_B5', 'SR_B6', 'SR_B7']
            collection = collection.select(spectral_bands)

        return collection

    @classmethod
    def _get_blended_collection(
        cls,
        geometry: Geometry,
        date_range: DateRange,
        cloud_cover_max: float = 20
    ) -> ee.ImageCollection:
        """Create blended collection for ISRO (50% Sentinel-2 + 50% Landsat-8)"""

        # Get Sentinel-2 collection
        s2_collection = cls.get_collection("sentinel-2", geometry, date_range, cloud_cover_max)
        s2_standardized = s2_collection.map(lambda img: cls.standardize_bands(img, "sentinel-2"))

        # Get Landsat-8 collection
        l8_collection = cls.get_collection("landsat-8", geometry, date_range, cloud_cover_max)
        l8_standardized = l8_collection.map(lambda img: cls.standardize_bands(img, "landsat-8"))

        # Merge collections (50-50 blend)
        blended = s2_standardized.merge(l8_standardized)

        return blended

    @classmethod
    def collection_to_info(cls, collection: ee.ImageCollection, source: str, limit: int = 10) -> List[Dict]:
        """Convert EE ImageCollection to info list"""

        collection_list = collection.limit(limit).toList(limit)
        size = collection_list.size().getInfo()

        results = []
        for i in range(min(size, limit)):
            image = ee.Image(collection_list.get(i))
            info = image.getInfo()

            properties = info.get('properties', {})

            # Convert timestamp to DD-MM-YYYY
            timestamp = properties.get('system:time_start')
            if timestamp:
                dt = datetime.fromtimestamp(timestamp / 1000)
                date_str = format_to_dd_mm_yyyy(dt)
            else:
                date_str = "Unknown"

            image_info = {
                "source": source,
                "image_id": info.get('id', ''),
                "date": date_str,
                "bounds": info.get('geometry', {}),
            }

            # Source-specific metadata
            if source == "sentinel-2":
                image_info["cloud_cover"] = properties.get('CLOUDY_PIXEL_PERCENTAGE', 0)
                image_info["bands"] = ["B2", "B3", "B4", "B8", "B11", "B12"]
                image_info["resolution"] = "10m"
            elif source in ["landsat-8", "landsat-9"]:
                image_info["cloud_cover"] = properties.get('CLOUD_COVER', 0)
                image_info["bands"] = ["SR_B2", "SR_B3", "SR_B4", "SR_B5", "SR_B6", "SR_B7"]
                image_info["resolution"] = "30m"
            elif source == "isro-resourcesat":
                # ISRO metadata (blended data)
                image_info["cloud_cover"] = properties.get('CLOUDY_PIXEL_PERCENTAGE', properties.get('CLOUD_COVER', 0))
                image_info["bands"] = ["red", "green", "blue", "nir"]
                image_info["resolution"] = "23.5m"

            results.append(image_info)

        return results

    @classmethod
    def calculate_ndvi(cls, image: ee.Image, source: str) -> ee.Image:
        """Calculate NDVI for an image"""

        bands = cls.BAND_MAPPING.get(source)
        if not bands:
            raise ValueError(f"NDVI not supported for source: {source}")

        nir = image.select(bands['nir'])
        red = image.select(bands['red'])

        ndvi = nir.subtract(red).divide(nir.add(red)).rename('NDVI')
        return ndvi

    @classmethod
    def create_composite(
        cls,
        collections: List[ee.ImageCollection],
        method: str = "median"
    ) -> ee.Image:
        """Create composite from multiple collections"""

        # Merge all collections
        merged = collections[0]
        for collection in collections[1:]:
            merged = merged.merge(collection)

        # Apply compositing method
        if method == "median":
            return merged.median()
        elif method == "mean":
            return merged.mean()
        elif method == "mosaic":
            return merged.mosaic()
        else:
            raise ValueError(f"Unknown compositing method: {method}")

    @classmethod
    def standardize_bands(cls, image: ee.Image, source: str) -> ee.Image:
        """Standardize band names across sources"""
        bands = cls.BAND_MAPPING.get(source)
        if not bands:
            return image

        # Select and rename to standard names
        standard_image = image.select(
            [bands['red'], bands['green'], bands['blue'], bands['nir']],
            ['red', 'green', 'blue', 'nir']
        )

        return standard_image

    @staticmethod
    def get_map_url(image: ee.Image, vis_params: Dict) -> str:
        """Generate map tile URL"""
        try:
            map_id = image.getMapId(vis_params)
            return map_id['tile_fetcher'].url_format
        except Exception as e:
            print(f"Error generating map URL: {e}")
            return None

    @staticmethod
    def calculate_area(geometry: ee.Geometry) -> float:
        """Calculate area in km²"""
        area_m2 = geometry.area().getInfo()
        return area_m2 / 1_000_000
