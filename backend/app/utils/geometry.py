from shapely.geometry import shape, Polygon
from shapely.validation import explain_validity
from geoalchemy2.shape import from_shape
from geoalchemy2 import Geometry
from sqlalchemy.sql import func
from sqlalchemy import select

from app.schemas.geometry import GeoJSONPolygon

from sqlalchemy.orm import Session
from geoalchemy2 import Geography
from sqlalchemy import func, select
from sqlalchemy.sql import cast

from app.models.region import Region
#from app.utils.geometry import GeometryValidationError

# Business Rules
MIN_AREA_KM2 = 0.1        # Minimum 0.1 km²
MAX_AREA_KM2 = 5000       # Maximum 5000 km²
MAX_COORDINATES = 1000    # Prevent abuse


class GeometryValidationError(ValueError):
    """Raised when geometry validation fails."""


def geojson_to_shapely(geojson: GeoJSONPolygon) -> Polygon:
    """
    Convert GeoJSON Polygon to Shapely Polygon.
    """
    polygon = shape(geojson.dict())

    if not isinstance(polygon, Polygon):
        raise GeometryValidationError("Geometry must be a Polygon")

    return polygon


def validate_shapely_polygon(polygon: Polygon) -> None:
    """
    Validate polygon topology and geometry correctness.
    """
    if polygon.is_empty:
        raise GeometryValidationError("Polygon is empty")

    if not polygon.is_valid:
        reason = explain_validity(polygon)
        raise GeometryValidationError(f"Invalid polygon: {reason}")

    if polygon.area == 0:
        raise GeometryValidationError("Polygon area is zero")

    if polygon.geom_type != "Polygon":
        raise GeometryValidationError("Only Polygon geometry is allowed")


def shapely_to_postgis(polygon: Polygon, srid: int = 4326):
    """
    Convert Shapely Polygon to PostGIS-compatible geometry.
    """
    return from_shape(polygon, srid=srid)


def compute_area_km2(polygon: Polygon) -> float:
    """
    Compute area in square kilometers using geography conversion.
    Uses PostGIS accuracy model conceptually (lon/lat).
    """
    # Shapely area is meaningless in EPSG:4326
    # Area must be computed using geography in DB later
    # This is a placeholder to enforce explicit handling
    raise RuntimeError(
        "Area computation must be done via PostGIS geography cast"
    )


def compute_area_km2_db(db: Session, geom) -> float:
    """
    Compute area in square kilometers using PostGIS geography.

    Uses:
        ST_Area(geometry::geography) / 1e6
    """
    
    if geom is None:
        raise GeometryValidationError("Geometry is required for area computation")

    # Proper cast to geography
    area_query = select(
        func.ST_Area(
            cast(geom, Geography)
        )
    )

    result = db.execute(area_query).scalar()

    if result is None or result <= 0:
        raise GeometryValidationError("Computed area is invalid")

    return result / 1_000_000


def enforce_business_rules(polygon, area_km2: float) -> None:
    """
    Enforce application-level constraints on geometry and area.
    """

    # Coordinate count check
    #total_coords = sum(len(ring) for ring in polygon.exterior.coords for _ in [0])
    total_coords = len(polygon.exterior.coords)
    if total_coords > MAX_COORDINATES:
        raise GeometryValidationError(
            f"Too many coordinates (max {MAX_COORDINATES})"
        )
    

    # Minimum area
    if area_km2 < MIN_AREA_KM2:
        raise GeometryValidationError(
            f"Region too small (minimum {MIN_AREA_KM2} km²)"
        )

    # Maximum area
    if area_km2 > MAX_AREA_KM2:
        raise GeometryValidationError(
            f"Region too large (maximum {MAX_AREA_KM2} km²)"
        )
