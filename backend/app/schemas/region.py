from pydantic import BaseModel, Field
from app.schemas.geometry import GeoJSONPolygon

from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, Field
from app.schemas.geometry import GeoJSONPolygon

class RegionCreate(BaseModel):
    geometry: GeoJSONPolygon = Field(
        ..., description="Region boundary as GeoJSON Polygon"
    )

class RegionResponse(BaseModel):
    id: UUID
    geometry: GeoJSONPolygon
    area_km2: float
    created_at: datetime

    class Config:
        orm_mode = True

