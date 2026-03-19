from sqlalchemy.orm import Session
from geoalchemy2.shape import from_shape
from shapely.geometry import Polygon

from app.core.database import SessionLocal
from app.models.region import Region


def run_test():
    db: Session = SessionLocal()

    try:
        print("🚨 Starting rollback test")

        polygon = Polygon([
            (77.5, 12.9),
            (77.6, 12.9),
            (77.6, 13.0),
            (77.5, 13.0),
            (77.5, 12.9),
        ])

        geom = from_shape(polygon, srid=4326)

        # ❌ Intentionally violate NOT NULL constraint
        region = Region(
            geometry=geom,
            area_km2=None,   # <-- THIS WILL FAIL
        )

        db.add(region)
        db.commit()  # ❌ Must fail

        print("❌ ERROR: Commit should not have succeeded")

    except Exception as e:
        print("✅ Exception caught as expected")
        db.rollback()

        count = db.query(Region).count()
        print(f"Region count after rollback: {count}")

        assert count == 0, "❌ Rollback failed — row exists!"

        print("✅ Rollback verified, no partial data")

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
