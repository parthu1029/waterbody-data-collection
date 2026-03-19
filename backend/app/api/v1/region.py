from fastapi import APIRouter

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.region import RegionCreate, RegionResponse
from app.services.region_service import RegionService
from app.core.exceptions import ValidationError, NotFoundError

from uuid import UUID

from typing import List

from app.schemas.api_response import SuccessResponse

import csv
import io
import json

from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import select
from geoalchemy2.functions import ST_AsGeoJSON

from app.core.database import get_db
from app.models.region import Region
from fastapi import Depends

router = APIRouter(
    prefix="/regions",
    tags=["Regions"],
)


@router.post(
    "",
    response_model=SuccessResponse[RegionResponse],
    status_code=status.HTTP_201_CREATED,
)
def create_region(
    payload: RegionCreate,
    db: Session = Depends(get_db),
):
    result = RegionService.create_region(db, payload)   
    return {"success": True, "data": result}



@router.get(
    "/{region_id}",
    response_model=SuccessResponse[RegionResponse],
)
def get_region(
    region_id: UUID,
    db: Session = Depends(get_db),
):
    result = RegionService.get_region_by_id(db, region_id)
    return {"success": True, "data": result}


@router.get(
    "",
     response_model=SuccessResponse[list[RegionResponse]],
)
def list_regions(
    skip: int = 0,
    limit: int = 5000,
    db: Session = Depends(get_db),
):
    result = RegionService.list_regions(
        db,
        skip=skip,
        limit=limit,
    )
    return {"success": True, "data": result}



@router.get(
    "/bbox",
    response_model=SuccessResponse[List[RegionResponse]],
)
def get_regions_bbox(
    min_lon: float,
    min_lat: float,
    max_lon: float,
    max_lat: float,
    db: Session = Depends(get_db),
):
    result = RegionService.get_regions_in_bbox(
        db,
        min_lon=min_lon,
        min_lat=min_lat,
        max_lon=max_lon,
        max_lat=max_lat,
    )
    return {"success": True, "data": result}



@router.get(
    "/contains",
    response_model=SuccessResponse[list[RegionResponse]],
)
def regions_containing_point(
    lon: float,
    lat: float,
    db: Session = Depends(get_db),
):
    result = RegionService.get_regions_containing_point(
        db,
        lon=lon,
        lat=lat,
    )
    return {"success": True, "data": result}



@router.get(
    "/near",
    response_model=SuccessResponse[list[RegionResponse]],
)
def regions_near_point(
    lon: float,
    lat: float,
    radius_m: float,
    db: Session = Depends(get_db),
):
    result = RegionService.get_regions_near_point(
        db,
        lon=lon,
        lat=lat,
        radius_m=radius_m,
    )
    return {"success": True, "data": result}



@router.get("/export/csv")
def export_regions_csv(db: Session = Depends(get_db)):

    query = db.query(
        Region.id,
        Region.area_km2,
        ST_AsGeoJSON(Region.geometry).label("geometry")
    )

    regions = query.all()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "region_id",
        "area_km2",
        "coordinates"
    ])

    for region in regions:

        geojson = json.loads(region.geometry)

        writer.writerow([
            str(region.id),
            region.area_km2,
            geojson["coordinates"]
        ])

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={
            "Content-Disposition": "attachment; filename=regions.csv"
        }
    )
    

@router.delete("/{region_id}")
def delete_region(region_id: UUID, db: Session = Depends(get_db)):

    region = db.query(Region).filter(Region.id == region_id).first()

    if not region:
        raise HTTPException(status_code=404, detail="Region not found")

    db.delete(region)
    db.commit()

    return {
        "success": True,
        "message": "Region deleted"
    }

@router.get("/ping")
def ping():
    return {"msg": "region router works"}
