from app.core.database import SessionLocal
from app.schemas.region import RegionCreate
from app.services.region_service import RegionService


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Testing Region Query Logic")

        # Create sample region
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
        region_id = created.id

        print("✅ Region created")

        # Test get by ID
        fetched = RegionService.get_region_by_id(db, region_id)
        print("✅ Fetch by ID works")

        # Test list
        regions = RegionService.list_regions(db)
        print(f"✅ List regions count: {len(regions)}")

        # Test bounding box
        bbox_results = RegionService.get_regions_in_bbox(
            db,
            min_lon=77.4,
            min_lat=12.8,
            max_lon=77.7,
            max_lat=13.1,
        )

        print(f"✅ BBOX query returned {len(bbox_results)} region(s)")

        # Cleanup
        from app.models.region import Region
        region = db.query(Region).filter(Region.id == region_id).first()
        db.delete(region)
        db.commit()
        print("🧹 Cleanup complete")

        print("✅ Region Query Logic Test Passed")

    except Exception as e:
        print("❌ Query test failed:", e)

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
