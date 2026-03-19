from sqlalchemy.orm import Session

from app.schemas.region import RegionCreate, RegionResponse
from app.models.region import Region
from app.services.mappers import region_to_response

from app.utils.geometry import (
    geojson_to_shapely,
    validate_shapely_polygon,
    shapely_to_postgis,
    compute_area_km2_db,
    enforce_business_rules,
    GeometryValidationError,
)

from uuid import UUID
from sqlalchemy import select
from geoalchemy2.functions import ST_MakeEnvelope

from geoalchemy2.functions import ST_Intersects
from geoalchemy2.functions import ST_Contains
from geoalchemy2 import WKTElement
from geoalchemy2.functions import ST_DWithin
from geoalchemy2.functions import ST_Overlaps

from sqlalchemy.exc import SQLAlchemyError
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    DatabaseError,
)



class RegionService:

    @staticmethod
    def create_region(db: Session, payload: RegionCreate) -> RegionResponse:
        """
        Full region creation workflow.
        """

        try:
            # 1 Convert GeoJSON → Shapely
            polygon = geojson_to_shapely(payload.geometry)

            # 2️ Validate topology
            validate_shapely_polygon(polygon)

            # 3️ Convert → PostGIS geometry
            postgis_geom = shapely_to_postgis(polygon)

            # 4️ Compute area using PostGIS
            area_km2 = compute_area_km2_db(db, postgis_geom)

            # 5️ Enforce business constraints
            enforce_business_rules(polygon, area_km2)

            # 6️ Create ORM object
            region = Region(
                geometry=postgis_geom,
                area_km2=area_km2,
            )

            # 7️ Persist inside transaction
            db.add(region)
            db.commit()
            db.refresh(region)

            # 8️ Convert ORM → Response schema
            return region_to_response(region)

        except GeometryValidationError as e:
            db.rollback()
            raise ValidationError(str(e))

        except SQLAlchemyError as e:
            db.rollback()
            raise DatabaseError("Database operation failed") from e

        except Exception as e:
            db.rollback()
            raise ValidationError("Unexpected error occurred") from e


    @staticmethod
    def get_region_by_id(db: Session, region_id: UUID) -> RegionResponse:
        region = db.query(Region).filter(Region.id == region_id).first()

        if not region:
            raise NotFoundError("Region not found")

        return region_to_response(region)

    
    @staticmethod
    def list_regions(db: Session, skip: int = 0, limit: int = 50):
        regions = (
            db.query(Region)
            .offset(skip)
            .limit(limit)
            .all()
        )

        return [region_to_response(r) for r in regions]


    @staticmethod
    def get_regions_in_bbox(
        db: Session,
        min_lon: float,
        min_lat: float,
        max_lon: float,
        max_lat: float,
    ):
        bbox = ST_MakeEnvelope(
            min_lon,
            min_lat,
            max_lon,
            max_lat,
            4326,
        )

        regions = (
            db.query(Region)
            .filter(Region.geometry.op("&&")(bbox))
            .all()
        )

        return [region_to_response(r) for r in regions]
 
 
    @staticmethod
    def get_regions_intersecting(db: Session, geom):
        regions = (
            db.query(Region)
            .filter(ST_Intersects(Region.geometry, geom))
            .all()
        )

        return [region_to_response(r) for r in regions]
    
    
    @staticmethod
    def get_regions_containing_point(db: Session, lon: float, lat: float):
        point = WKTElement(f"POINT({lon} {lat})", srid=4326)

        regions = (
            db.query(Region)
            .filter(ST_Contains(Region.geometry, point))
            .all()
        )

        return [region_to_response(r) for r in regions]
    
    
    @staticmethod
    def get_regions_near_point(db: Session, lon: float, lat: float, radius_m: float):
        point = WKTElement(f"POINT({lon} {lat})", srid=4326)

        regions = (
            db.query(Region)
            .filter(
                ST_DWithin(
                    Region.geometry.cast("geography"),
                    point.cast("geography"),
                    radius_m,
                )
            )
            .all()
        )

        return [region_to_response(r) for r in regions]
    
    
    @staticmethod
    def get_overlapping_regions(db: Session, geom):
        regions = (
            db.query(Region)
            .filter(ST_Overlaps(Region.geometry, geom))
            .all()
        )

        return [region_to_response(r) for r in regions]
    
    