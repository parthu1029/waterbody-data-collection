from app.models.enums import PredictionStatus


VALID_TRANSITIONS = {
    PredictionStatus.PENDING: [
        PredictionStatus.RUNNING,
    ],
    PredictionStatus.RUNNING: [
        PredictionStatus.COMPLETED,
        PredictionStatus.FAILED,
    ],
    PredictionStatus.COMPLETED: [],
    PredictionStatus.FAILED: [],
}


def can_transition(current, new) -> bool:
    return new in VALID_TRANSITIONS[current]
