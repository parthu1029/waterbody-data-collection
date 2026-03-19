from app.core.database import SessionLocal
from app.schemas.region import RegionCreate
from app.services.region_service import RegionService


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Testing Region Service Layer")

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

        response = RegionService.create_region(db, payload)

        print("✅ Region created successfully")
        print("ID:", response.id)
        print("Area:", response.area_km2)
        print("Geometry Type:", response.geometry.type)

        # Cleanup
        region_id = response.id
        from app.models.region import Region
        region = db.query(Region).filter(Region.id == region_id).first()
        db.delete(region)
        db.commit()
        print("🧹 Cleanup complete")

        print("✅ Service test passed")

    except Exception as e:
        print("❌ Service test failed:", e)

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
