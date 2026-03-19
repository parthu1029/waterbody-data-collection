from fastapi import APIRouter

from fastapi import Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.prediction import (
    PredictionCreate,
    PredictionResponse,
)
from app.schemas.api_response import SuccessResponse
from app.services.prediction_service import PredictionService

from uuid import UUID

from app.schemas.prediction import PredictionSaveRequest

from app.schemas.overlay import OverlayResponse
from app.core.exceptions import ValidationError

router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"],
)


@router.post(
    "",
    response_model=SuccessResponse[PredictionResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_prediction(
    payload: PredictionCreate,
    db: Session = Depends(get_db),
):
    prediction = PredictionService.create_and_run_prediction(
        db=db,
        region_id=payload.region_id,
        model_name=payload.model_name,
        model_version=payload.model_version,
    )

    return {
        "success": True,
        "data": PredictionResponse.from_orm(prediction),
    }



@router.get(
    "/{prediction_id}",
    response_model=SuccessResponse[PredictionResponse],
    status_code=status.HTTP_200_OK,
)
def get_prediction(
    prediction_id: UUID,
    db: Session = Depends(get_db),
):
    prediction = PredictionService.get_prediction_by_id(
        db,
        prediction_id,
    )

    return {
        "success": True,
        "data": PredictionResponse.from_orm(prediction),
    }


@router.post(
    "/{prediction_id}/save",
    response_model=SuccessResponse[PredictionResponse],
    status_code=status.HTTP_200_OK,
)
def save_prediction_result(
    prediction_id: UUID,
    payload: PredictionSaveRequest,
    db: Session = Depends(get_db),
):
    prediction = PredictionService.get_prediction_by_id(
        db,
        prediction_id,
    )

    prediction = PredictionService.save_result(
        db,
        prediction,
        payload.result_data,
    )

    return {
        "success": True,
        "data": PredictionResponse.from_orm(prediction),
    }


@router.get(
    "/{prediction_id}/overlay",
    response_model=SuccessResponse[OverlayResponse],
)
def get_prediction_overlay(
    prediction_id: UUID,
    db: Session = Depends(get_db),
):

    prediction = PredictionService.get_prediction_by_id(
        db,
        prediction_id,
    )

    if not prediction.is_saved:
        raise ValidationError("Prediction result not saved")

    overlay = PredictionService.get_overlay_metadata(prediction)

    return {
        "success": True,
        "data": overlay
    }