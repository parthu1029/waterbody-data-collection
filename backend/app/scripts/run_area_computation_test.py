from shapely.geometry import Polygon
from geoalchemy2.shape import from_shape

from app.core.database import SessionLocal
from app.utils.geometry import compute_area_km2_db
from app.utils.geometry import GeometryValidationError


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Starting area computation test")

        # Define a simple square near Bangalore
        polygon = Polygon([
            (77.5, 12.9),
            (77.6, 12.9),
            (77.6, 13.0),
            (77.5, 13.0),
            (77.5, 12.9),
        ])

        print("✅ Polygon created")

        # Convert to PostGIS geometry
        geom = from_shape(polygon, srid=4326)
        print("✅ Converted to PostGIS geometry")

        # Compute area using PostGIS
        area_km2 = compute_area_km2_db(db, geom)

        print(f"📐 Computed area (km²): {area_km2}")

        # Basic sanity check
        if area_km2 <= 0:
            raise RuntimeError("❌ Area should be positive")

        if area_km2 > 10000:
            raise RuntimeError("❌ Area too large — likely SRID error")

        print("✅ Area computation looks valid")

    except GeometryValidationError as e:
        print(f"❌ Geometry validation error: {e}")

    except Exception as e:
        print(f"❌ Unexpected error: {e}")

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
