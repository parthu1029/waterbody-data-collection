from shapely.geometry import Polygon
from geoalchemy2.shape import from_shape

from app.core.database import SessionLocal
from app.utils.geometry import (
    compute_area_km2_db,
    enforce_business_rules,
)


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Testing business rules")

        polygon = Polygon([
            (77.5, 12.9),
            (77.6, 12.9),
            (77.6, 13.0),
            (77.5, 13.0),
            (77.5, 12.9),
        ])

        geom = from_shape(polygon, srid=4326)

        area = compute_area_km2_db(db, geom)
        print(f"Computed area: {area} km²")

        enforce_business_rules(polygon, area)

        print("✅ Business rules passed")

    except Exception as e:
        print(f"❌ Business rule failure: {e}")

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
