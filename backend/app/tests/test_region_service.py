import pytest
from uuid import uuid4

from app.schemas.region import RegionCreate
from app.services.region_service import RegionService
from app.core.exceptions import ValidationError, NotFoundError


# ---------- VALID CREATION ----------

def test_create_region_success(db):
    payload = RegionCreate(
        geometry={
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 12.9],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                    [77.5, 12.9],
                ]
            ],
        }
    )

    region = RegionService.create_region(db, payload)

    assert region.id is not None
    assert region.area_km2 > 0
    assert region.geometry.type == "Polygon"


# ---------- INVALID GEOMETRY ----------

def test_invalid_geometry_rejected(db):
    payload = RegionCreate(
        geometry={
            "type": "Polygon",
            "coordinates": [
                [
                    [0, 0],
                    [1, 1],
                    [1, 0],
                    [0, 1],
                    [0, 0],
                ]
            ],
        }
    )

    with pytest.raises(ValidationError):
        RegionService.create_region(db, payload)


# ---------- NOT FOUND ----------

def test_get_region_not_found(db):
    with pytest.raises(NotFoundError):
        RegionService.get_region_by_id(db, uuid4())


# ---------- BBOX QUERY ----------

def test_bbox_query(db):
    payload = RegionCreate(
        geometry={
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 12.9],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                    [77.5, 12.9],
                ]
            ],
        }
    )

    created = RegionService.create_region(db, payload)

    results = RegionService.get_regions_in_bbox(
        db,
        77.4, 12.8,
        77.7, 13.1,
    )

    ids = [r.id for r in results]

    assert created.id in ids


# ---------- CONTAINS QUERY ----------

def test_contains_query(db):
    payload = RegionCreate(
        geometry={
            "type": "Polygon",
            "coordinates": [
                [
                    [77.5, 12.9],
                    [77.6, 12.9],
                    [77.6, 13.0],
                    [77.5, 13.0],
                    [77.5, 12.9],
                ]
            ],
        }
    )

    created = RegionService.create_region(db, payload)

    results = RegionService.get_regions_containing_point(
        db,
        77.55,
        12.95,
    )

    ids = [r.id for r in results]

    assert created.id in ids
