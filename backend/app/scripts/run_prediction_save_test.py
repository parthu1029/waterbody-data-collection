from app.core.database import SessionLocal
from app.models.prediction import Prediction
from app.services.prediction_service import PredictionService


def run_test():
    db = SessionLocal()

    try:
        prediction = db.query(Prediction).first()

        if not prediction:
            print("❌ No prediction found")
            return

        print("Before save:", prediction.is_saved)

        PredictionService.save_result(
            db,
            prediction,
            result_data={
                "mask": "mock_result",
                "confidence": 0.95,
            },
        )

        print("After save:", prediction.is_saved)
        print("Result:", prediction.result_data)

    finally:
        db.close()


if __name__ == "__main__":
    run_test()
