import time
from sqlalchemy.orm import Session

from app.models.prediction import Prediction
from app.models.enums import PredictionStatus
from app.services.prediction_lifecycle import can_transition
from app.core.exceptions import ValidationError

from uuid import UUID
from app.core.exceptions import NotFoundError

from app.services.storage_service import StorageService

class PredictionService:

    @staticmethod
    def create_prediction(
        db: Session,
        region_id,
        model_name: str,
        model_version: str,
    ) -> Prediction:
        """
        Create prediction in PENDING state.
        """

        prediction = Prediction(
            region_id=region_id,
            model_name=model_name,
            model_version=model_version,
            status=PredictionStatus.PENDING,
        )

        db.add(prediction)
        db.commit()
        db.refresh(prediction)

        return prediction

    # ---------- MOCK PIPELINE ----------
    @staticmethod
    def run_mock_pipeline(db: Session, prediction: Prediction):

        try:
            PredictionService._update_status(
                db,
                prediction,
                PredictionStatus.RUNNING,
            )

            # simulate processing
            time.sleep(1)

            # simulate failure example (optional)
            # raise Exception("Mock failure")

            PredictionService._update_status(
                db,
                prediction,
                PredictionStatus.COMPLETED,
            )

            return prediction

        except Exception as e:
            PredictionService.mark_failed(
                db,
                prediction,
                str(e),
            )
            return prediction

    # ---------- SAFE STATUS UPDATE ----------
    @staticmethod
    def _update_status(
        db: Session,
        prediction: Prediction,
        new_status: PredictionStatus,
    ):
        current = prediction.status

        if not can_transition(current, new_status):
            raise ValidationError(
                f"Invalid status transition: {current} → {new_status}"
            )

        prediction.status = new_status
        db.commit()
        db.refresh(prediction)
    
    
        @staticmethod
        def save_result(
            db: Session,
            prediction: Prediction,
            result_data: dict,
        ):
            """
            Persist prediction result only when user chooses.
            """

            prediction.result_data = result_data
            prediction.is_saved = True

            db.commit()
            db.refresh(prediction)

            return prediction
    
    @staticmethod
    def mark_failed(
        db: Session,
        prediction: Prediction,
        error: str,
    ):
        """
        Move prediction to FAILED state safely.
        """

        PredictionService._update_status(
            db,
            prediction,
            PredictionStatus.FAILED,
        )

        prediction.error_message = str(error)
        db.commit()
        db.refresh(prediction)

        return prediction
    
        
    @staticmethod
    def save_result(
        db: Session,
        prediction: Prediction,
        result_data: dict,
    ):
        """
        Persist prediction result asset when user explicitly saves it.
        """

        # rule 1: prediction must be completed
        if prediction.status != PredictionStatus.COMPLETED:
            raise ValidationError(
                "Only completed predictions can be saved"
            )

        # rule 2: prevent double save
        if prediction.is_saved:
            raise ValidationError(
                "Prediction already saved"
            )

        # save result to storage
        file_path = StorageService.save_prediction_asset(
            prediction.id,
            result_data,
        )

        # store reference in DB
        prediction.asset_path = file_path
        prediction.is_saved = True

        db.commit()
        db.refresh(prediction)

        return prediction

    @staticmethod
    def create_and_run_prediction(
        db: Session,
        region_id,
        model_name: str,
        model_version: str,
    ):
        """
        Create prediction + run mock pipeline.
        """

        prediction = PredictionService.create_prediction(
            db=db,
            region_id=region_id,
            model_name=model_name,
            model_version=model_version,
        )

        prediction = PredictionService.run_mock_pipeline(
            db,
            prediction,
        )

        return prediction


    @staticmethod
    def get_prediction_by_id(
        db: Session,
        prediction_id: UUID,
    ):
        prediction = (
            db.query(Prediction)
            .filter(Prediction.id == prediction_id)
            .first()
        )

        if not prediction:
            raise NotFoundError("Prediction not found")

        return prediction

    
    @staticmethod
    def get_overlay_metadata(prediction):
        
        region = prediction.region

        bbox = region.geometry.bounds

        return {
            "prediction_id": prediction.id,
            "overlay_type": "geojson",
            "asset_url": prediction.asset_path,
            "bbox": bbox,
            "style": {
                "color": "#0077ff",
                "opacity": 0.6
            }
        }
