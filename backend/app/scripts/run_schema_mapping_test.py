from shapely.geometry import Polygon
from geoalchemy2.shape import from_shape

from app.core.database import SessionLocal
from app.models.region import Region
from app.services.mappers import region_to_response
from app.utils.geometry import compute_area_km2_db


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Testing Schema ↔ ORM mapping")

        polygon = Polygon([
            (77.5, 12.9),
            (77.6, 12.9),
            (77.6, 13.0),
            (77.5, 13.0),
            (77.5, 12.9),
        ])

        geom = from_shape(polygon, srid=4326)
        area = compute_area_km2_db(db, geom)

        region = Region(
            geometry=geom,
            area_km2=area,
        )

        db.add(region)
        db.commit()
        db.refresh(region)

        print("✅ ORM region created")

        response = region_to_response(region)

        print("✅ Converted to response schema")
        print("Response ID:", response.id)
        print("Response Area:", response.area_km2)
        print("Response Geometry Type:", response.geometry.type)

        # Cleanup
        db.delete(region)
        db.commit()
        print("🧹 Cleanup complete")

        print("✅ Mapping validation successful")

    except Exception as e:
        print("❌ Mapping test failed:", e)

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
