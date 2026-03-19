from fastapi import APIRouter
from app.api.v1.region import router as region_router

from app.api.v1.prediction import router as prediction_router

api_router = APIRouter(prefix="/api")

api_router.include_router(region_router)
api_router.include_router(prediction_router)

