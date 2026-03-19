import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.models.base import Base

from sqlalchemy import Enum as SQLEnum
from app.models.enums import PredictionStatus

from sqlalchemy import Boolean, JSON

from sqlalchemy import Text

class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    # relation to region
    region_id = Column(
        UUID(as_uuid=True),
        ForeignKey("regions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # model metadata
    model_name = Column(String, nullable=False)
    model_version = Column(String, nullable=False)

    # pipeline state
    status = Column(
        SQLEnum(PredictionStatus, name="prediction_status"),
        nullable=False,
        default=PredictionStatus.PENDING,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # relationship
    region = relationship(
        "Region",
        back_populates="predictions",
    )
    
    # whether user saved this result
    is_saved = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    # store prediction output (GeoJSON / metadata)
    result_data = Column(
        JSON,
        nullable=True,
    )

    error_message = Column(
        Text,
        nullable=True,
    )
    
    asset_path = Column(
        String,
        nullable=True,
    )

