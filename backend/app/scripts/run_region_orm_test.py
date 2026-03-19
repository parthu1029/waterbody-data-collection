from sqlalchemy.orm import Session
from geoalchemy2.shape import from_shape
from shapely.geometry import Polygon

from app.core.database import SessionLocal
from app.models.region import Region


def run_test():
    db: Session = SessionLocal()

    try:
        # Define a simple polygon (Bangalore-like area)
        polygon = Polygon([
            (77.5, 12.9),
            (77.6, 12.9),
            (77.6, 13.0),
            (77.5, 13.0),
            (77.5, 12.9),
        ])

        # Convert Shapely → PostGIS geometry
        geom = from_shape(polygon, srid=4326)

        # Compute area using PostGIS later; store dummy for now
        area_km2 = 12.34

        # Create Region instance
        region = Region(
            geometry=geom,
            area_km2=area_km2,
        )

        # Insert
        db.add(region)
        db.commit()
        db.refresh(region)

        print("✅ Insert successful")
        print(f"Region ID: {region.id}")

        # Fetch it back
        fetched = db.query(Region).filter(Region.id == region.id).first()

        assert fetched is not None, "❌ Region not found"

        print("✅ Fetch successful")
        print(f"Fetched ID: {fetched.id}")
        print(f"Fetched area_km2: {fetched.area_km2}")
        print(f"Fetched geometry SRID: {fetched.geometry.srid}")

        # Cleanup
        db.delete(fetched)
        db.commit()
        print("🧹 Cleanup successful")

    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    run_test()
