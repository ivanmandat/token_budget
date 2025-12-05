"""
name: Token Budget Filter
description: Ограничение месячного использования токенов для пользователей OpenWebUI с поддержкой лимитов по моделям
author: Token Budget System
version: 2.0.0
"""

import sqlite3
import os
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import logging

try:
    import tiktoken
except ImportError:
    tiktoken = None
    logging.warning("tiktoken not installed, using basic token estimation")

# Путь к БД OpenWebUI
DB_PATH = os.getenv("OPENWEBUI_DB_PATH", "/opt/open-webui/venv/lib/python3.12/site-packages/open_webui/data/webui.db")

# Логирование
log = logging.getLogger(__name__)


def get_db_connection():
    """Подключение к БД OpenWebUI"""
    return sqlite3.connect(DB_PATH)


def init_tables():
    """Создание таблиц для лимитов и статистики"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Таблица лимитов пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_limits (
                user_id TEXT PRIMARY KEY,
                monthly_limit BIGINT NOT NULL DEFAULT 1000000,
                current_month_tokens BIGINT DEFAULT 0,
                reset_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Таблица статистики использования
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                tokens_used INTEGER NOT NULL,
                model_name TEXT,
                request_id TEXT
            )
        """)
        
        # Таблица конфигурации
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_budget_config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Инициализация дефолтного лимита, если его нет
        cursor.execute("""
            INSERT OR IGNORE INTO token_budget_config (key, value)
            VALUES ('default_monthly_limit', '1000000')
        """)
        
        conn.commit()
        log.info("Token budget tables initialized successfully")
    except Exception as e:
        log.error(f"Error initializing tables: {e}")
        conn.rollback()
    finally:
        conn.close()


def get_default_limit():
    """Получить дефолтный лимит из конфигурации"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT value FROM token_budget_config 
            WHERE key = 'default_monthly_limit'
        """)
        result = cursor.fetchone()
        if result:
            return int(result[0])
    except Exception as e:
        log.error(f"Error getting default limit: {e}")
    finally:
        conn.close()
    
    return 1000000  # Дефолтное значение


def estimate_tokens(messages):
    """Оценка токенов в запросе"""
    if tiktoken:
        try:
            encoding = tiktoken.get_encoding("cl100k_base")
            total = 0
            for msg in messages:
                if isinstance(msg, dict):
                    content = msg.get("content", "")
                else:
                    content = str(msg)
                total += len(encoding.encode(content))
            return total
        except Exception as e:
            log.warning(f"Error estimating tokens with tiktoken: {e}")
    
    # Простая оценка: ~4 символа на токен
    total_chars = 0
    for msg in messages:
        if isinstance(msg, dict):
            content = msg.get("content", "")
        else:
            content = str(msg)
        total_chars += len(str(content))
    return total_chars // 4


def count_tokens_from_response(response):
    """Подсчёт токенов из ответа API"""
    try:
        log.info(f"count_tokens - response type: {type(response)}, keys: {list(response.keys()) if isinstance(response, dict) else 'not a dict'}")
        
        if isinstance(response, dict):
            # OpenAI-совместимый формат
            usage = response.get("usage", {})
            if usage:
                total = usage.get("total_tokens", 0)
                if total > 0:
                    log.info(f"Found tokens in usage: {total}")
                    return total
            
            # Альтернативные форматы
            if "total_tokens" in response:
                log.info(f"Found total_tokens directly: {response['total_tokens']}")
                return response["total_tokens"]
            
            # Попробуем оценить по сообщениям, если есть tiktoken
            if tiktoken:
                text = ""
                
                # Извлекаем текст из последнего сообщения (ответ ассистента)
                if "messages" in response:
                    messages = response.get("messages", [])
                    if messages:
                        last_msg = messages[-1]
                        if isinstance(last_msg, dict):
                            text = last_msg.get("content", "")
                
                # Или из message
                elif "message" in response:
                    msg = response.get("message", {})
                    if isinstance(msg, dict):
                        text = msg.get("content", "")
                
                if text:
                    encoding = tiktoken.get_encoding("cl100k_base")
                    tokens = len(encoding.encode(text))
                    log.info(f"Estimated {tokens} tokens from text (length: {len(text)})")
                    return tokens
        
        log.warning(f"Could not find tokens in response. Response sample: {str(response)[:300]}")
        return 0
        
    except Exception as e:
        log.error(f"Error counting tokens: {e}", exc_info=True)
        return 0


def match_model_pattern(model_name: str, pattern: str) -> bool:
    """
    Проверяет соответствие имени модели паттерну.
    Поддерживает wildcards: * и ?
    
    Примеры:
        gpt-4* соответствует gpt-4, gpt-4-turbo, gpt-4o
        ollama/* соответствует ollama/llama3, ollama/mistral
        * соответствует любой модели
    """
    import fnmatch
    return fnmatch.fnmatch(model_name.lower(), pattern.lower())


def get_model_limit(model_name: str):
    """
    Получить лимит для конкретной модели из model_limits.
    Возвращает (limit, description) или (None, None) если нет правила.
    
    NULL limit = безлимит
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Получаем все активные правила, отсортированные по приоритету
        cursor.execute("""
            SELECT model_pattern, monthly_limit, description
            FROM model_limits
            WHERE is_active = 1
            ORDER BY priority ASC
        """)
        
        rules = cursor.fetchall()
        
        # Ищем первое подходящее правило
        for pattern, limit, description in rules:
            if match_model_pattern(model_name, pattern):
                log.info(f"Model {model_name} matched pattern '{pattern}': limit={limit if limit else 'unlimited'}")
                return limit, description
        
        log.info(f"No rule found for model {model_name}")
        return None, None
        
    except Exception as e:
        log.error(f"Error getting model limit: {e}")
        return None, None
        
    finally:
        conn.close()


def get_effective_limit(user_id: str, model_name: str = None):
    """
    Получить эффективный лимит для пользователя и модели.
    
    Приоритет:
    1. Лимит конкретной модели (из model_limits) если указана модель
    2. Общий лимит пользователя (из token_limits)
    
    Возвращает: (limit, current, reset_date, source)
    где source = 'model' | 'user' | 'default'
    limit = None означает безлимит
    """
    
    # 1. Если указана модель, проверяем лимит модели
    if model_name:
        model_limit, model_desc = get_model_limit(model_name)
        
        # Если есть правило для модели
        if model_limit is not None or model_desc is not None:
            # NULL = безлимит, проверяем не нужно
            if model_limit is None:
                log.info(f"Model {model_name} has unlimited tokens")
                return None, 0, None, 'model_unlimited'
            
            # Есть лимит модели, но нужно проверять общий счётчик пользователя
            # для подсчёта использования
            user_limit, user_current, user_reset = get_user_limit_basic(user_id)
            
            # Используем МЕНЬШИЙ из лимитов (модель или пользователь)
            effective_limit = min(model_limit, user_limit) if user_limit else model_limit
            
            log.info(f"Using model limit {model_limit:,} for {model_name} (user limit: {user_limit:,})")
            return effective_limit, user_current, user_reset, 'model'
    
    # 2. Используем общий лимит пользователя
    user_limit, user_current, user_reset = get_user_limit_basic(user_id)
    log.info(f"Using user limit {user_limit:,} for user {user_id}")
    return user_limit, user_current, user_reset, 'user'


def get_user_limit_basic(user_id):
    """Базовая функция для получения лимита пользователя (без проверки модели)"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT monthly_limit, current_month_tokens, reset_date 
            FROM token_limits 
            WHERE user_id = ?
        """, (user_id,))
        
        result = cursor.fetchone()
        
        if result:
            limit, current, reset_date_str = result
            reset_date = datetime.strptime(reset_date_str, "%Y-%m-%d").date()
            
            # Проверка необходимости сброса (новый месяц)
            today = datetime.now().date()
            if today > reset_date:
                # Сброс счётчика и обновление даты
                new_reset_date = (datetime.now() + timedelta(days=32)).replace(day=1).date()
                update_user_limit(user_id, limit, 0, new_reset_date)
                return limit, 0, new_reset_date
            
            return limit, current, reset_date
        else:
            # Создаём новую запись с дефолтным лимитом
            default_limit = get_default_limit()
            reset_date = (datetime.now() + timedelta(days=32)).replace(day=1).date()
            create_user_limit(user_id, default_limit, reset_date)
            return default_limit, 0, reset_date
            
    except Exception as e:
        log.error(f"Error getting user limit: {e}")
        # Возвращаем дефолтные значения при ошибке
        default_limit = get_default_limit()
        return default_limit, 0, datetime.now().date()
    finally:
        conn.close()


def create_user_limit(user_id, limit, reset_date):
    """Создать запись лимита для пользователя"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO token_limits (user_id, monthly_limit, reset_date)
            VALUES (?, ?, ?)
        """, (user_id, limit, reset_date))
        conn.commit()
        log.info(f"Created token limit for user {user_id}: {limit} tokens/month")
    except Exception as e:
        log.error(f"Error creating user limit: {e}")
        conn.rollback()
    finally:
        conn.close()


def update_user_limit(user_id, limit, current_tokens, reset_date):
    """Обновить лимит пользователя"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE token_limits 
            SET monthly_limit = ?, current_month_tokens = ?, 
                reset_date = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (limit, current_tokens, reset_date, user_id))
        conn.commit()
    except Exception as e:
        log.error(f"Error updating user limit: {e}")
        conn.rollback()
    finally:
        conn.close()


def update_user_usage(user_id, tokens_used, model_name=None):
    """Обновить использование токенов пользователем"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Добавляем запись в статистику
        cursor.execute("""
            INSERT INTO token_usage (user_id, tokens_used, model_name)
            VALUES (?, ?, ?)
        """, (user_id, tokens_used, model_name))
        
        # Обновляем счётчик текущего месяца
        cursor.execute("""
            UPDATE token_limits 
            SET current_month_tokens = current_month_tokens + ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (tokens_used, user_id))
        
        conn.commit()
        log.debug(f"Updated usage for user {user_id}: +{tokens_used} tokens")
    except Exception as e:
        log.error(f"Error updating user usage: {e}")
        conn.rollback()
    finally:
        conn.close()


# Инициализация таблиц при загрузке модуля
init_tables()


class Filter:
    """Filter Function для ограничения токенов"""
    
    async def inlet(self, body: dict, __user__: Optional[Dict[str, Any]] = None) -> dict:
        """Проверка лимита перед отправкой запроса"""
        try:
            # Извлекаем данные
            messages = body.get("messages", [])
            model = body.get("model", {})
            
            user_id = __user__.get("id") if __user__ and isinstance(__user__, dict) else None
            if not user_id:
                log.warning("No user ID in request, skipping limit check")
                return body
            
            # Получаем имя модели
            model_name = model.get("id", "unknown") if isinstance(model, dict) else str(model)
            
            # Оценка токенов в запросе
            estimated_tokens = estimate_tokens(messages)
            
            # Получение эффективного лимита (с учётом модели)
            limit, current, reset_date, source = get_effective_limit(user_id, model_name)
            
            # Проверка лимита (если он не безлимитный)
            if limit is not None:
                if current + estimated_tokens > limit:
                    error_msg = (
                        f"Monthly token limit exceeded for model '{model_name}'. "
                        f"Used: {current:,}/{limit:,} tokens. "
                        f"Reset date: {reset_date}. "
                        f"Request would use ~{estimated_tokens:,} tokens. "
                        f"(Limit source: {source})"
                    )
                    log.warning(f"Token limit exceeded for user {user_id}: {error_msg}")
                    raise Exception(error_msg)
                
                log.info(f"User {user_id} using {model_name}: {current:,}/{limit:,} tokens, request approved (~{estimated_tokens:,} estimated, source: {source})")
            else:
                log.info(f"User {user_id} using {model_name}: UNLIMITED tokens (source: {source})")
            
            return body
            
        except Exception as e:
            # Если это наше исключение о лимите, пробрасываем дальше
            if "token limit exceeded" in str(e).lower():
                raise
            # Для других ошибок логируем и пропускаем запрос
            log.error(f"Error in inlet filter: {e}")
            return body
    
    async def outlet(self, body: dict, __user__: Optional[Dict[str, Any]] = None) -> dict:
        """Подсчёт токенов после получения ответа"""
        try:
            user_id = __user__.get("id") if __user__ and isinstance(__user__, dict) else None
            if not user_id:
                log.warning("No user ID in outlet, skipping token counting")
                return body
            
            # Подсчёт токенов из ответа
            tokens_used = count_tokens_from_response(body)
            
            if tokens_used > 0:
                model = body.get("model", {})
                model_name = model.get("id", "unknown") if isinstance(model, dict) else str(model)
                update_user_usage(user_id, tokens_used, model_name)
                log.info(f"✅ User {user_id[:8]}... used {tokens_used:,} tokens for model {model_name}")
            else:
                log.warning(f"⚠️ Could not determine token usage for user {user_id[:8]}...")
                log.debug(f"Body keys: {list(body.keys())}")
            
            return body
            
        except Exception as e:
            log.error(f"❌ Error in outlet filter: {e}", exc_info=True)
            # Не блокируем ответ при ошибке подсчёта
            return body

