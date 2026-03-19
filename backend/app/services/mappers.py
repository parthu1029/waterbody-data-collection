from geoalchemy2.shape import to_shape
from shapely.geometry import mapping

from app.models.region import Region
from app.schemas.region import RegionResponse


def region_to_response(region: Region) -> RegionResponse:
    """
    Convert ORM Region → API Response Schema.
    """

    shapely_geom = to_shape(region.geometry)

    geojson = mapping(shapely_geom)

    return RegionResponse(
        id=region.id,
        geometry=geojson,
        area_km2=region.area_km2,
        created_at=region.created_at,
    )
