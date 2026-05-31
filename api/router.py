from fastapi import APIRouter

from api.routes.health import router as health_router
from api.routes.chat import router as chat_router
from api.routes.documents import router as documents_router

router = APIRouter()

router.include_router(health_router, prefix="/health", tags=["health"])
router.include_router(chat_router, prefix="/chat", tags=["chat"])
router.include_router(documents_router, prefix="/documents", tags=["documents"])
