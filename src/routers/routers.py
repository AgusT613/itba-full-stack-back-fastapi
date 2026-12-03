from fastapi import APIRouter
from src.constants.constants import API_PREFIX
from src.routers.api import health
from src.routers.api.auth import auth
from src.routers.api.itbank import itbank

api_router = APIRouter(prefix=API_PREFIX)

api_router.include_router(health.router)
api_router.include_router(itbank.router)
api_router.include_router(auth.router)
