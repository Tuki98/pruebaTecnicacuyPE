from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
import pika
from typing import Dict, Any

from app.config import get_settings, Settings
from app.shared.database import get_db

router = APIRouter()

async def check_database(db: AsyncSession) -> Dict[str, Any]:
    try:
        await db.execute(text("SELECT 1"))
        return {"status": "healthy"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

async def check_rabbitmq(settings: Settings) -> Dict[str, Any]:
    try:
        params = pika.URLParameters(settings.rabbitmq_url)
        connection = pika.BlockingConnection(params)
        if connection.is_open:
            connection.close()
            return {"status": "healthy"}
        return {"status": "unhealthy", "error": "Connection not open"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

@router.get("/health")
async def health_check(
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings)
) -> Dict[str, Any]:
    """
    Health check endpoint that verifies the status of all dependencies.
    """
    db_status = await check_database(db)
    rabbit_status = await check_rabbitmq(settings)
    
    status_code = 200
    if db_status["status"] != "healthy" or rabbit_status["status"] != "healthy":
        status_code = 503  # Service Unavailable
    
    return {
        "status": "healthy" if status_code == 200 else "unhealthy",
        "services": {
            "database": db_status,
            "rabbitmq": rabbit_status
        }
    }
