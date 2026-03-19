from shapely.geometry import Polygon
from app.schemas.geometry import GeoJSONPolygon
from app.utils.geometry import (
    geojson_to_shapely,
    validate_shapely_polygon,
    GeometryValidationError,
)


def run_test():
    print("🧪 Testing Geometry Validation Utilities (Phase 3.2)")
    print("-" * 50)

    # ✅ Valid polygon
    valid_geojson = GeoJSONPolygon(
        type="Polygon",
        coordinates=[
            [
                [77.5, 12.9],
                [77.6, 12.9],
                [77.6, 13.0],
                [77.5, 13.0],
                [77.5, 12.9],
            ]
        ],
    )

    try:
        polygon = geojson_to_shapely(valid_geojson)
        validate_shapely_polygon(polygon)
        print("✅ Valid geometry passed")
    except GeometryValidationError as e:
        print("❌ Valid geometry failed:", e)

    # ❌ Self-intersecting polygon
    invalid_geojson = GeoJSONPolygon(
        type="Polygon",
        coordinates=[
            [
                [0, 0],
                [1, 1],
                [1, 0],
                [0, 1],
                [0, 0],
            ]
        ],
    )

    try:
        polygon = geojson_to_shapely(invalid_geojson)
        validate_shapely_polygon(polygon)
        print("❌ Self-intersecting polygon was accepted")
    except GeometryValidationError:
        print("✅ Rejected self-intersecting polygon")

    # ❌ Zero area polygon
    zero_area_geojson = GeoJSONPolygon(
        type="Polygon",
        coordinates=[
            [
                [0, 0],
                [1, 1],
                [2, 2],
                [0, 0],
            ]
        ],
    )

    try:
        polygon = geojson_to_shapely(zero_area_geojson)
        validate_shapely_polygon(polygon)
        print("❌ Zero-area polygon was accepted")
    except GeometryValidationError:
        print("✅ Rejected zero-area polygon")

    print("-" * 50)
    print("Phase 3.2 Geometry Validation Test Complete")


if __name__ == "__main__":
    run_test()
