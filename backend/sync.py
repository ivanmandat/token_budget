import os
import httpx
import logging
from typing import List, Dict, Any
from datetime import datetime, timedelta

from database import get_default_limit, create_user_limit, get_user_limit

log = logging.getLogger(__name__)

OPENWEBUI_URL = os.getenv("OPENWEBUI_URL", "https://llm.krit.pro")
OPENWEBUI_API_KEY = os.getenv("OPENWEBUI_API_KEY")


async def sync_users_from_openwebui() -> Dict[str, Any]:
    """Синхронизация пользователей из OpenWebUI"""
    if not OPENWEBUI_API_KEY:
        raise Exception("OPENWEBUI_API_KEY not configured")
    
    api_url = f"{OPENWEBUI_URL}/api/v1/users"
    
    try:
        async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
            response = await client.get(
                api_url,
                headers={"Authorization": f"Bearer {OPENWEBUI_API_KEY}"}
            )
            
            if response.status_code != 200:
                error_msg = f"Failed to fetch users from OpenWebUI: {response.status_code}"
                log.error(error_msg)
                raise Exception(error_msg)
            
            users = response.json()
            
            # Создаём записи лимитов для новых пользователей
            default_limit = get_default_limit()
            reset_date = (datetime.now() + timedelta(days=32)).replace(day=1).date().isoformat()
            
            created = 0
            for user in users:
                user_id = user.get("id")
                if not user_id:
                    continue
                
                # Проверяем существование записи
                existing = get_user_limit(user_id)
                if not existing:
                    # Создаём новую запись с дефолтным лимитом
                    create_user_limit(user_id, default_limit, reset_date)
                    created += 1
            
            log.info(f"Synced {len(users)} users, created {created} new limit records")
            
            return {
                "status": "success",
                "users_total": len(users),
                "new_users": created
            }
            
    except httpx.TimeoutException:
        error_msg = "Timeout while fetching users from OpenWebUI"
        log.error(error_msg)
        raise Exception(error_msg)
    except httpx.RequestError as e:
        error_msg = f"Request error while fetching users: {e}"
        log.error(error_msg)
        raise Exception(error_msg)
    except Exception as e:
        log.error(f"Error syncing users: {e}")
        raise

