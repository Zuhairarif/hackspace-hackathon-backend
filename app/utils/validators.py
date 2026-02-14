from datetime import datetime
from typing import Tuple

def parse_dd_mm_yyyy(date_str: str) -> datetime:
    """Parse DD-MM-YYYY format to datetime"""
    try:
        return datetime.strptime(date_str, "%d-%m-%Y")
    except ValueError:
        raise ValueError(f"Invalid date format: {date_str}. Expected DD-MM-YYYY")

def format_to_dd_mm_yyyy(dt: datetime) -> str:
    """Format datetime to DD-MM-YYYY"""
    return dt.strftime("%d-%m-%Y")

def validate_date_range(start: str, end: str) -> Tuple[datetime, datetime]:
    """Validate and parse date range"""
    start_dt = parse_dd_mm_yyyy(start)
    end_dt = parse_dd_mm_yyyy(end)

    if end_dt <= start_dt:
        raise ValueError("End date must be after start date")

    if (end_dt - start_dt).days > 730:
        raise ValueError("Date range cannot exceed 730 days (2 years)")

    return start_dt, end_dt

def validate_geometry_bounds(coordinates):
    """Validate geometry coordinates are within valid bounds"""
    def check_coords(coords):
        # Handle Point geometry: [lon, lat]
        if len(coords) == 2 and isinstance(coords[0], (int, float)) and isinstance(coords[1], (int, float)):
            lon, lat = coords[0], coords[1]
            if lon < -180 or lon > 180:
                raise ValueError(f"Longitude {lon} out of bounds [-180, 180]")
            if lat < -90 or lat > 90:
                raise ValueError(f"Latitude {lat} out of bounds [-90, 90]")
            return

        # Handle Polygon/MultiPolygon: nested arrays
        for coord in coords:
            if isinstance(coord, list):
                if len(coord) >= 2 and isinstance(coord[0], (int, float)) and isinstance(coord[1], (int, float)):
                    # This is a coordinate pair [lon, lat]
                    lon, lat = coord[0], coord[1]
                    if lon < -180 or lon > 180:
                        raise ValueError(f"Longitude {lon} out of bounds [-180, 180]")
                    if lat < -90 or lat > 90:
                        raise ValueError(f"Latitude {lat} out of bounds [-90, 90]")
                else:
                    # This is a nested array, recurse
                    check_coords(coord)

    check_coords(coordinates)
