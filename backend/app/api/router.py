"""
API Router

Main API router that includes all endpoint routers.
"""
from fastapi import APIRouter
from app.api.endpoints import jobs, upload, mapping, validation, generate, download

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(
    jobs.router,
    prefix="/jobs",
    tags=["Jobs"],
)

api_router.include_router(
    upload.router,
    prefix="/upload",
    tags=["Upload"],
)

api_router.include_router(
    mapping.router,
    prefix="/mapping",
    tags=["Mapping"],
)

api_router.include_router(
    validation.router,
    prefix="/validate",
    tags=["Validation"],
)

api_router.include_router(
    generate.router,
    prefix="/generate",
    tags=["Generation"],
)

api_router.include_router(
    download.router,
    prefix="/download",
    tags=["Download"],
)
