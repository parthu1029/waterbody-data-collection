from app.core.database import SessionLocal
from app.models.region import Region
from app.services.prediction_service import PredictionService


def run_test():
    db = SessionLocal()

    try:
        region = db.query(Region).first()

        if not region:
            print("❌ No region found")
            return

        # create fresh prediction (pending state)
        prediction = PredictionService.create_prediction(
            db,
            region_id=region.id,
            model_name="mock_unet",
            model_version="v1",
        )

        print("Before:", prediction.status)

        # move to running first (valid lifecycle)
        PredictionService._update_status(
            db,
            prediction,
            prediction.status.RUNNING,
        )

        # simulate failure
        PredictionService.mark_failed(
            db,
            prediction,
            "Forced pipeline failure",
        )

        print("After:", prediction.status)
        print("Error:", prediction.error_message)

    finally:
        db.close()


if __name__ == "__main__":
    run_test()
