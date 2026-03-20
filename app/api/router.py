from fastapi import APIRouter

from app.modules.auth.router import router as auth_router
from app.modules.campaigns.router import router as campaigns_router
from app.modules.coupons.router import router as coupons_router
from app.modules.validation.router import router as validation_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(campaigns_router)
api_router.include_router(coupons_router)
api_router.include_router(validation_router)
