import ee
from typing import Dict, List, Tuple
from app.models.requests import Geometry
from app.services.gee_service import GEEService

class LandCoverService:
    """Land cover classification service"""

    # Classification color scheme
    COLORS = {
        "water": "#0000FF",
        "vegetation": "#00FF00",
        "urban": "#FF0000",
        "barren": "#FFFF00",
        "forest": "#006400",
        "snow": "#FFFFFF"
    }

    @classmethod
    def classify_ndvi_based(
        cls,
        composite: ee.Image,
        source: str,
        classes: List[str]
    ) -> ee.Image:
        """Simple NDVI-based classification"""

        # Calculate NDVI
        ndvi = GEEService.calculate_ndvi(composite, source)

        # Initialize classification image
        classification = ee.Image(0)

        # Class mapping
        class_values = {
            "water": 1,
            "urban": 2,
            "barren": 3,
            "vegetation": 4,
            "forest": 5
        }

        # NDVI thresholds:
        # Water: NDVI < 0
        # Urban: 0 <= NDVI < 0.2
        # Barren: 0.2 <= NDVI < 0.3
        # Vegetation: 0.3 <= NDVI < 0.6
        # Forest: NDVI >= 0.6

        if "water" in classes:
            water = ndvi.lt(0)
            classification = classification.where(water, class_values["water"])

        if "urban" in classes:
            urban = ndvi.gte(0).And(ndvi.lt(0.2))
            classification = classification.where(urban, class_values["urban"])

        if "barren" in classes:
            barren = ndvi.gte(0.2).And(ndvi.lt(0.3))
            classification = classification.where(barren, class_values["barren"])

        if "vegetation" in classes:
            vegetation = ndvi.gte(0.3).And(ndvi.lt(0.6))
            classification = classification.where(vegetation, class_values["vegetation"])

        if "forest" in classes:
            forest = ndvi.gte(0.6)
            classification = classification.where(forest, class_values["forest"])

        return classification.rename('classification')

    @classmethod
    def calculate_statistics(
        cls,
        classification: ee.Image,
        geometry: Geometry,
        classes: List[str],
        scale: int = 30
    ) -> Tuple[Dict, float]:
        """Calculate area statistics for each class"""

        ee_geometry = GEEService.geometry_to_ee(geometry)

        # Class value mapping
        class_mapping = {
            "water": 1,
            "urban": 2,
            "barren": 3,
            "vegetation": 4,
            "forest": 5
        }

        results = {}
        total_area = 0

        # Calculate pixel area
        pixel_area = ee.Image.pixelArea()

        for class_name in classes:
            class_value = class_mapping.get(class_name)
            if not class_value:
                continue

            # Create mask for current class
            class_mask = classification.eq(class_value)
            masked_area = pixel_area.updateMask(class_mask)

            # Calculate area
            stats = masked_area.reduceRegion(
                reducer=ee.Reducer.sum(),
                geometry=ee_geometry,
                scale=scale,
                maxPixels=1e9,
                bestEffort=True
            )

            area_m2 = stats.get('area').getInfo() or 0
            area_km2 = area_m2 / 1_000_000

            results[class_name] = {
                "area_km2": round(area_km2, 2),
                "percentage": 0,
                "color": cls.COLORS.get(class_name, "#CCCCCC")
            }

            total_area += area_km2

        # Calculate percentages
        for class_name in results:
            if total_area > 0:
                results[class_name]["percentage"] = round(
                    (results[class_name]["area_km2"] / total_area) * 100, 1
                )

        return results, total_area

    @classmethod
    def get_classification_map_url(cls, classification: ee.Image, classes: List[str]) -> str:
        """Generate map URL for classification"""

        # Create palette based on classes
        palette = []
        for class_name in ["water", "urban", "barren", "vegetation", "forest"]:
            if class_name in classes:
                palette.append(cls.COLORS[class_name].lstrip('#'))

        vis_params = {
            'min': 0,
            'max': 5,
            'palette': palette
        }

        return GEEService.get_map_url(classification, vis_params)

    @classmethod
    def calculate_ndvi_stats(
        cls,
        composite: ee.Image,
        source: str,
        geometry: Geometry
    ) -> Dict:
        """Calculate NDVI statistics"""

        ndvi = GEEService.calculate_ndvi(composite, source)
        ee_geometry = GEEService.geometry_to_ee(geometry)

        stats = ndvi.reduceRegion(
            reducer=ee.Reducer.mean().combine(
                ee.Reducer.min(), '', True
            ).combine(
                ee.Reducer.max(), '', True
            ).combine(
                ee.Reducer.stdDev(), '', True
            ),
            geometry=ee_geometry,
            scale=30,
            maxPixels=1e9,
            bestEffort=True
        )

        stats_info = stats.getInfo()

        return {
            "mean": round(stats_info.get('NDVI_mean', 0), 3),
            "min": round(stats_info.get('NDVI_min', 0), 3),
            "max": round(stats_info.get('NDVI_max', 0), 3),
            "std_dev": round(stats_info.get('NDVI_stdDev', 0), 3)
        }

    @classmethod
    def get_vegetation_health(cls, mean_ndvi: float) -> str:
        """Determine vegetation health from mean NDVI"""
        if mean_ndvi < 0.2:
            return "poor"
        elif mean_ndvi < 0.4:
            return "moderate"
        elif mean_ndvi < 0.6:
            return "healthy"
        else:
            return "very_healthy"

    @classmethod
    def compare_classifications(
        cls,
        class_stats_1: Dict,
        class_stats_2: Dict
    ) -> Dict:
        """Compare two classification results"""

        differences = {}
        total_diff = 0

        # Calculate absolute differences in percentages
        all_classes = set(class_stats_1.keys()) | set(class_stats_2.keys())

        for class_name in all_classes:
            pct_1 = class_stats_1.get(class_name, {}).get("percentage", 0)
            pct_2 = class_stats_2.get(class_name, {}).get("percentage", 0)

            diff = pct_1 - pct_2
            differences[class_name] = round(diff, 2)
            total_diff += abs(diff)

        # Agreement percentage (100 - average difference)
        agreement = max(0, 100 - (total_diff / len(all_classes)))

        return {
            "differences": differences,
            "agreement_percentage": round(agreement, 1),
            "total_difference": round(total_diff, 1)
        }
