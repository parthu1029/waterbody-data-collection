from uuid import UUID
from app.models.enums import PredictionStatus

from typing import Any, Dict

from pydantic import BaseModel, Field
from uuid import UUID


class PredictionCreate(BaseModel):
    region_id: UUID

    model_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
    )

    model_version: str = Field(
        ...,
        min_length=1,
        max_length=50,
    )



class PredictionResponse(BaseModel):
    id: UUID
    region_id: UUID
    model_name: str
    model_version: str
    status: PredictionStatus
    is_saved: bool

    class Config:
        orm_mode = True


class PredictionSaveRequest(BaseModel):
    result_data: Dict[str, Any]
