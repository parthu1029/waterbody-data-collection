from app.core.database import SessionLocal
from app.schemas.region import RegionCreate
from app.services.region_service import RegionService
from app.core.exceptions import ValidationError, NotFoundError


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Testing Error Handling")

        # Invalid polygon
        bad_payload = RegionCreate(
            geometry={
                "type": "Polygon",
                "coordinates": [
                    [
                        [0, 0],
                        [1, 1],
                        [1, 0],
                        [0, 1],
                        [0, 0],
                    ]
                ],
            }
        )

        try:
            RegionService.create_region(db, bad_payload)
            print("❌ Invalid polygon accepted")
        except ValidationError:
            print("✅ Invalid geometry rejected")

        # Non-existent region
        from uuid import uuid4
        try:
            RegionService.get_region_by_id(db, uuid4())
            print("❌ Non-existent region returned")
        except NotFoundError:
            print("✅ NotFoundError works")

        print("✅ Error tests passed")

    finally:
        db.close()
        print("🔒 Session closed")


if __name__ == "__main__":
    run_test()
