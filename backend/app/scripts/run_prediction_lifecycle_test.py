from app.services.prediction_lifecycle import can_transition
from app.models.enums import PredictionStatus


def run_test():
    print("🧪 Testing prediction lifecycle")

    print(
        "pending → running:",
        can_transition(
            PredictionStatus.PENDING,
            PredictionStatus.RUNNING,
        ),
    )

    print(
        "pending → completed:",
        can_transition(
            PredictionStatus.PENDING,
            PredictionStatus.COMPLETED,
        ),
    )


if __name__ == "__main__":
    run_test()
