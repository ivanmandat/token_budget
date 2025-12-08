"""
Модуль авторизации и проверки прав доступа
"""

from fastapi import Header, HTTPException, Depends
import requests
import os
import logging
from typing import Optional, Dict

log = logging.getLogger(__name__)

# URL OpenWebUI API
OPENWEBUI_URL = os.getenv("OPENWEBUI_URL", "https://llm.krit.pro")


async def get_current_user(authorization: Optional[str] = Header(None)) -> Dict:
    """
    Получить текущего пользователя из OpenWebUI по токену.
    
    Токен передается в заголовке Authorization: Bearer <token>
    
    Returns:
        Dict с информацией о пользователе:
        {
            "id": "user-id",
            "email": "user@example.com",
            "name": "User Name",
            "role": "admin" | "user",
            ...
        }
    
    Raises:
        HTTPException 401 если токен невалиден или отсутствует
    """
    if not authorization:
        raise HTTPException(
            status_code=401, 
            detail="Authorization header required. Please provide a valid token."
        )
    
    # Извлечь токен из заголовка
    token = authorization.replace("Bearer ", "").strip()
    
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Token is empty"
        )
    
    try:
        # Запрос к OpenWebUI API для проверки токена
        response = requests.get(
            f"{OPENWEBUI_URL}/api/v1/auths/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        
        if response.status_code == 401:
            raise HTTPException(
                status_code=401,
                detail="Invalid or expired token"
            )
        
        response.raise_for_status()
        user = response.json()
        
        log.info(f"User authenticated: {user.get('email')} (role: {user.get('role')})")
        return user
        
    except requests.exceptions.Timeout:
        log.error("Timeout when connecting to OpenWebUI API")
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable (timeout)"
        )
    except requests.exceptions.ConnectionError:
        log.error(f"Cannot connect to OpenWebUI API at {OPENWEBUI_URL}")
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable (connection error)"
        )
    except HTTPException:
        # Пробросить HTTPException дальше
        raise
    except Exception as e:
        log.error(f"Error authenticating user: {e}")
        raise HTTPException(
            status_code=401,
            detail=f"Authentication failed: {str(e)}"
        )


def is_admin(user: Dict) -> bool:
    """
    Проверить является ли пользователь администратором.
    
    Args:
        user: Dict с информацией о пользователе из get_current_user()
    
    Returns:
        True если пользователь админ, False иначе
    """
    return user.get("role") == "admin"


def require_admin(user: Dict = Depends(get_current_user)) -> Dict:
    """
    Dependency для endpoints требующих прав администратора.
    
    Usage:
        @router.get("/admin-only")
        async def admin_endpoint(user: Dict = Depends(require_admin)):
            return {"message": "Admin access granted"}
    
    Raises:
        HTTPException 403 если пользователь не админ
    """
    if not is_admin(user):
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )
    return user


def get_optional_user(authorization: Optional[str] = Header(None)) -> Optional[Dict]:
    """
    Попытаться получить пользователя, но не требовать авторизацию.
    Полезно для публичных endpoints с опциональной аутентификацией.
    
    Returns:
        Dict с пользователем или None если не авторизован
    """
    if not authorization:
        return None
    
    try:
        token = authorization.replace("Bearer ", "").strip()
        response = requests.get(
            f"{OPENWEBUI_URL}/api/v1/auths/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            return None
            
    except Exception as e:
        log.warning(f"Optional auth failed: {e}")
        return None

