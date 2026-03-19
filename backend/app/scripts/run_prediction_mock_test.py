from app.core.database import SessionLocal
from app.models.region import Region
from app.services.prediction_service import PredictionService


def run_test():
    db = SessionLocal()

    try:
        print("🧪 Testing prediction mock pipeline")

        # get any region (must exist)
        region = db.query(Region).first()

        if not region:
            print("❌ No region found. Create one first.")
            return

        prediction = PredictionService.create_prediction(
            db=db,
            region_id=region.id,
            model_name="mock_unet",
            model_version="v1",
        )

        print("Created:", prediction.status)

        prediction = PredictionService.run_mock_pipeline(
            db,
            prediction,
        )

        print("Final status:", prediction.status)

        print("✅ Mock pipeline completed")

    finally:
        db.close()


if __name__ == "__main__":
    run_test()
