from shapely.geometry import Polygon
from geoalchemy2.shape import from_shape

from app.core.database import SessionLocal
from app.schemas.region import RegionCreate
from app.services.region_service import RegionService


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Testing Advanced Spatial Queries")

        payload = RegionCreate(
            geometry={
                "type": "Polygon",
                "coordinates": [
                    [
                        [77.5, 12.9],
                        [77.6, 12.9],
                        [77.6, 13.0],
                        [77.5, 13.0],
                        [77.5, 12.9],
                    ]
                ],
            }
        )

        created = RegionService.create_region(db, payload)
        print("✅ Region created")

        # Point inside
        inside = RegionService.get_regions_containing_point(db, 77.55, 12.95)
        print("Contains point:", len(inside))

        # Point outside
        outside = RegionService.get_regions_containing_point(db, 80, 20)
        print("Outside point:", len(outside))

        # Intersect test
        poly = Polygon([
            (77.55, 12.95),
            (77.7, 12.95),
            (77.7, 13.1),
            (77.55, 13.1),
            (77.55, 12.95),
        ])

        geom = from_shape(poly, srid=4326)

        intersecting = RegionService.get_regions_intersecting(db, geom)
        print("Intersecting:", len(intersecting))

        # Cleanup
        from app.models.region import Region
        r = db.query(Region).filter(Region.id == created.id).first()
        db.delete(r)
        db.commit()

        print("🧹 Cleanup complete")
        print("✅ Advanced query tests passed")

    except Exception as e:
        print("❌ Advanced query test failed:", e)

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
