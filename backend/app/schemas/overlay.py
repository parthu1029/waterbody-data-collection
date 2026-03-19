from pydantic import BaseModel
from uuid import UUID
from typing import List, Dict


class OverlayResponse(BaseModel):

    prediction_id: UUID
    overlay_type: str
    asset_url: str
    bbox: List[float]
    style: Dict

    class Config:
        orm_mode = True