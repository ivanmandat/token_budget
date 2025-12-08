from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging
import os

from api import config
# Используем упрощённую версию users без API запросов
from api import users_simple as users
from api import model_pricing
from models import SyncResponse

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
log = logging.getLogger(__name__)

app = FastAPI(
    title="Token Budget API",
    description="API для управления лимитами токенов в OpenWebUI с role-based доступом",
    version="4.0.0"
)

# CORS настройки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене указать конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутеров
app.include_router(users.router)
app.include_router(config.router)
app.include_router(model_pricing.router)


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "service": "Token Budget API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post("/api/sync")
async def sync_users():
    """Синхронизация пользователей (упрощённая версия - работает с БД напрямую)"""
    return {
        "status": "success",
        "message": "Данные берутся напрямую из БД OpenWebUI"
    }


if __name__ == "__main__":
    import uvicorn
    
    # Load from environment variables
    host = os.getenv("BACKEND_HOST", "0.0.0.0")
    port = int(os.getenv("BACKEND_PORT", "8000"))
    
    log.info(f"Starting Token Budget API on {host}:{port}")
    uvicorn.run(app, host=host, port=port)

