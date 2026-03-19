from typing import List, Literal
from pydantic import BaseModel, Field, validator


class GeoJSONPolygon(BaseModel):
    type: Literal["Polygon"] = Field(
        ..., description="GeoJSON type must be Polygon"
    )
    coordinates: List[List[List[float]]] = Field(
        ..., description="GeoJSON Polygon coordinates"
    )

    @validator("coordinates")
    def validate_polygon_coordinates(cls, coords):
        # GeoJSON Polygon rules:
        # - Must have at least one linear ring
        # - Each ring must have at least 4 points
        # - First and last point must be the same
        if len(coords) == 0:
            raise ValueError("Polygon must contain at least one linear ring")

        for ring in coords:
            if len(ring) < 4:
                raise ValueError("Linear ring must have at least 4 coordinates")

            if ring[0] != ring[-1]:
                raise ValueError("Linear ring must be closed (first == last)")

            for point in ring:
                if len(point) != 2:
                    raise ValueError("Each coordinate must be [lon, lat]")

                lon, lat = point
                if not (-180 <= lon <= 180):
                    raise ValueError("Longitude out of range")
                if not (-90 <= lat <= 90):
                    raise ValueError("Latitude out of range")

        return coords
