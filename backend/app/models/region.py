import uuid
from sqlalchemy import Column, DateTime, Float, func
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry
from app.models.base import Base

from sqlalchemy.orm import relationship


class Region(Base):
    __tablename__ = "regions"

    # Primary key
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
    )

    # Polygon geometry (EPSG:4326)
    geometry = Column(
        Geometry(
            geometry_type="POLYGON",
            srid=4326,
            spatial_index=True,
        ),
        nullable=False,
    )

    # Computed area (km²)
    area_km2 = Column(
        Float,
        nullable=False,
    )

    # Creation timestamp (UTC)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    predictions = relationship(
        "Prediction",
        back_populates="region",
        cascade="all, delete-orphan",
    )
