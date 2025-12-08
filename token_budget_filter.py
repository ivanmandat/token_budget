"""
name: Token Budget Filter
description: Cost-based monthly budget management with role-based access control
author: Token Budget System
version: 4.0.0
"""

import sqlite3
import os
from datetime import datetime, timedelta, date
from typing import Dict, Any, List, Optional, Tuple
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


def init_database():
    """
    Создать таблицы БД если их нет.
    Это критически важно - Filter Function должен сам создавать структуру БД,
    чтобы при неправильной структуре не падал доступ ко всем моделям.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 1. token_limits - лимиты бюджета пользователей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_limits (
                user_id TEXT PRIMARY KEY,
                monthly_budget REAL NOT NULL DEFAULT 20.0,
                current_month_spent REAL DEFAULT 0.0,
                reset_date DATE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 2. token_usage - статистика использования
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                input_tokens INTEGER NOT NULL,
                output_tokens INTEGER NOT NULL,
                cost REAL NOT NULL,
                model_name TEXT,
                request_id TEXT
            )
        """)
        
        # 3. token_budget_config - конфигурация системы
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS token_budget_config (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # 4. model_pricing - цены моделей
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS model_pricing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                model_pattern TEXT NOT NULL UNIQUE,
                input_price_per_1m REAL NOT NULL,
                output_price_per_1m REAL NOT NULL,
                description TEXT,
                priority INTEGER DEFAULT 1,
                is_active INTEGER DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Дефолтная конфигурация
        cursor.execute("""
            INSERT OR IGNORE INTO token_budget_config (key, value)
            VALUES ('default_monthly_budget', '20.0')
        """)
        
        # Дефолтное правило для неизвестных моделей (если нет ни одного правила)
        cursor.execute("SELECT COUNT(*) FROM model_pricing")
        if cursor.fetchone()[0] == 0:
            cursor.execute("""
                INSERT INTO model_pricing 
                (model_pattern, input_price_per_1m, output_price_per_1m, description, priority, is_active)
                VALUES ('*', 1.0, 3.0, 'Default pricing for unknown models', 1, 1)
            """)
            log.info("Created default pricing rule for '*' pattern")
        
        conn.commit()
        log.info("Database tables initialized successfully")
        
    except Exception as e:
        log.error(f"Error initializing database: {e}")
        conn.rollback()
    finally:
        conn.close()


def match_model_pattern(model_name: str, pattern: str) -> bool:
    """
    Проверяет соответствие имени модели паттерну.
    Поддерживает wildcards: * и ?
    """
    import fnmatch
    return fnmatch.fnmatch(model_name.lower(), pattern.lower())


def get_model_pricing(model_name: str) -> Tuple[float, float, str]:
    """
    Получить цены для конкретной модели из model_pricing.
    Возвращает (input_price, output_price, description).
    Цены указаны за 1M токенов в USD.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT model_pattern, input_price_per_1m, output_price_per_1m, description
            FROM model_pricing
            WHERE is_active = 1
            ORDER BY priority DESC
        """)
        
        rules = cursor.fetchall()
        
        for pattern, input_price, output_price, description in rules:
            if match_model_pattern(model_name, pattern):
                log.info(f"Model {model_name} matched pricing '{pattern}': ${input_price}/${output_price} per 1M")
                return input_price, output_price, description or pattern
        
        log.warning(f"No pricing found for model {model_name}, using defaults")
        return 1.0, 3.0, "Unknown model"
        
    except Exception as e:
        log.error(f"Error getting model pricing: {e}")
        return 1.0, 3.0, "Error"
        
    finally:
        conn.close()


def calculate_cost(input_tokens: int, output_tokens: int, model_name: str) -> float:
    """
    Рассчитать стоимость запроса в USD.
    """
    input_price, output_price, _ = get_model_pricing(model_name)
    cost = (input_tokens * input_price + output_tokens * output_price) / 1_000_000
    
    log.info(f"Cost: {input_tokens}in + {output_tokens}out = ${cost:.6f} ({model_name})")
    return cost


def get_default_budget() -> float:
    """Получить дефолтный месячный бюджет из конфигурации"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT value FROM token_budget_config WHERE key = 'default_monthly_budget'
        """)
        row = cursor.fetchone()
        if row:
            return float(row[0])
    except Exception as e:
        log.error(f"Error getting default budget: {e}")
    finally:
        conn.close()
    
    return 20.0  # Дефолтный бюджет $20/month


def get_user_budget(user_id: str) -> Tuple[float, float, str]:
    """
    Получить месячный бюджет пользователя.
    Возвращает: (monthly_budget_usd, current_spent_usd, reset_date)
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT monthly_budget, current_month_spent, reset_date
            FROM token_limits
            WHERE user_id = ?
        """, (user_id,))
        
        row = cursor.fetchone()
        
        if row:
            budget, spent, reset_date = row
            today = date.today()
            reset = date.fromisoformat(reset_date)
            
            if today >= reset:
                # Сбросить счётчик
                new_reset = (today + timedelta(days=32)).replace(day=1)
                cursor.execute("""
                    UPDATE token_limits
                    SET current_month_spent = 0.0,
                        reset_date = ?,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE user_id = ?
                """, (new_reset.isoformat(), user_id))
                conn.commit()
                
                log.info(f"Reset budget for {user_id}, next: {new_reset}")
                return budget, 0.0, new_reset.isoformat()
            
            return budget, spent, reset_date
        else:
            # Создать новую запись
            default_budget = get_default_budget()
            next_reset = (date.today() + timedelta(days=32)).replace(day=1)
            
            cursor.execute("""
                INSERT INTO token_limits (user_id, monthly_budget, current_month_spent, reset_date)
                VALUES (?, ?, 0.0, ?)
            """, (user_id, default_budget, next_reset.isoformat()))
            conn.commit()
            
            log.info(f"Created budget for {user_id}: ${default_budget}/month")
            return default_budget, 0.0, next_reset.isoformat()
            
    except Exception as e:
        log.error(f"Error getting user budget: {e}")
        return 20.0, 0.0, date.today().isoformat()
    finally:
        conn.close()


def update_user_spending(user_id: str, cost_usd: float, model_name: str, 
                        input_tokens: int, output_tokens: int, request_id: str = None):
    """
    Обновить расходы пользователя и записать в историю.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Обновить текущие расходы
        cursor.execute("""
            UPDATE token_limits
            SET current_month_spent = current_month_spent + ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
        """, (cost_usd, user_id))
        
        # Записать в историю
        cursor.execute("""
            INSERT INTO token_usage 
            (user_id, model_name, input_tokens, output_tokens, cost_usd, request_id, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (user_id, model_name, input_tokens, output_tokens, cost_usd, request_id))
        
        conn.commit()
        log.info(f"Updated spending for {user_id}: +${cost_usd:.6f}")
        
    except Exception as e:
        log.error(f"Error updating spending: {e}")
        conn.rollback()
    finally:
        conn.close()


def estimate_tokens(messages) -> int:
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
            log.warning(f"Error with tiktoken: {e}")
    
    # Fallback: ~4 символа на токен
    total_chars = 0
    for msg in messages:
        if isinstance(msg, dict):
            content = msg.get("content", "")
        else:
            content = str(msg)
        total_chars += len(str(content))
    return total_chars // 4


def count_tokens_from_response(response) -> Tuple[int, int]:
    """
    Подсчёт токенов из ответа API.
    Возвращает: (input_tokens, output_tokens)
    """
    try:
        if isinstance(response, dict):
            usage = response.get("usage", {})
            if usage:
                prompt_tokens = usage.get("prompt_tokens", 0)
                completion_tokens = usage.get("completion_tokens", 0)
                
                if prompt_tokens > 0 or completion_tokens > 0:
                    log.info(f"Tokens from usage: {prompt_tokens} input, {completion_tokens} output")
                    return prompt_tokens, completion_tokens
            
            # Попробовать оценить по тексту
            if tiktoken:
                text = ""
                if "messages" in response and response["messages"]:
                    last_msg = response["messages"][-1]
                    if isinstance(last_msg, dict):
                        text = last_msg.get("content", "")
                elif "message" in response:
                    msg = response.get("message", {})
                    if isinstance(msg, dict):
                        text = msg.get("content", "")
                
                if text:
                    encoding = tiktoken.get_encoding("cl100k_base")
                    output_tokens = len(encoding.encode(text))
                    log.info(f"Estimated {output_tokens} output tokens from text")
                    return 0, output_tokens
        
        log.warning("Could not extract tokens from response")
        return 0, 0
        
    except Exception as e:
        log.error(f"Error counting tokens: {e}")
        return 0, 0


class Filter:
    """
    OpenWebUI Filter для контроля бюджета на основе стоимости моделей.
    """
    
    def __init__(self):
        # Инициализировать БД при загрузке фильтра
        init_database()
        self.valves = None
    
    async def inlet(self, body: dict, __user__: Optional[Dict[str, Any]] = None) -> dict:
        """Проверка бюджета перед отправкой запроса"""
        try:
            user_id = __user__.get("id") if __user__ and isinstance(__user__, dict) else None
            if not user_id:
                log.warning("No user ID, skipping budget check")
                return body
            
            # Получить модель
            model = body.get("model", {})
            model_name = model.get("id", "unknown") if isinstance(model, dict) else str(model)
            
            # Оценить входные токены
            messages = body.get("messages", [])
            input_tokens = estimate_tokens(messages)
            
            # Получить цены модели
            input_price, output_price, _ = get_model_pricing(model_name)
            
            # Проверка на бесплатную модель (Ollama и т.д.)
            if input_price == 0.0 and output_price == 0.0:
                log.info(f"Model {model_name} is free, no budget check needed")
                return body
            
            # Получить бюджет пользователя
            budget, spent, reset_date = get_user_budget(user_id)
            
            # Оценить стоимость запроса (предполагаем output ≈ input)
            estimated_cost = calculate_cost(input_tokens, input_tokens, model_name)
            
            # Проверить бюджет
            if spent + estimated_cost > budget:
                # Получить цену текущей модели для информации
                input_price, output_price, _ = get_model_pricing(model_name)
                
                error_msg = (
                    f"⚠️ Месячный бюджет превышен!\n\n"
                    f"💰 Бюджет: ${budget:.2f}/месяц\n"
                    f"📊 Потрачено: ${spent:.2f} ({(spent/budget*100):.1f}%)\n"
                    f"💸 Стоимость этого запроса: ~${estimated_cost:.4f}\n"
                    f"📅 Бюджет обновится: {reset_date}\n\n"
                    f"💡 Рекомендации:\n"
                    f"   • Используйте бесплатные локальные модели (Ollama, LM Studio)\n"
                    f"   • Более дешёвые модели: GPT-5-nano (${input_price:.2f}), DeepSeek (от $0.27)\n"
                    f"   • Обратитесь к администратору для увеличения бюджета"
                )
                log.warning(f"Budget exceeded for user {user_id}: ${spent:.2f}/${budget:.2f}, need ${estimated_cost:.4f}")
                raise Exception(error_msg)
            
            log.info(f"Budget OK: ${spent:.2f}/${budget:.2f} (est. +${estimated_cost:.4f})")
            return body
            
        except Exception as e:
            error_str = str(e).lower()
            # Проверяем это ошибка превышения бюджета (на русском или английском)
            if "бюджет превышен" in error_str or "budget exceeded" in error_str:
                raise  # Пробрасываем наверх, чтобы пользователь увидел
            # Для других ошибок логируем и пропускаем запрос (чтобы не сломать систему)
            log.error(f"Error in inlet: {e}")
            import traceback
            traceback.print_exc()
            return body
    
    async def outlet(self, body: dict, __user__: Optional[Dict[str, Any]] = None) -> dict:
        """Подсчёт фактической стоимости после получения ответа"""
        try:
            user_id = __user__.get("id") if __user__ and isinstance(__user__, dict) else None
            if not user_id:
                log.warning("No user ID in outlet")
                return body
            
            # Получить модель
            model = body.get("model", {})
            model_name = model.get("id", "unknown") if isinstance(model, dict) else str(model)
            
            # Получить количество токенов
            input_tokens, output_tokens = count_tokens_from_response(body)
            
            if input_tokens == 0 and output_tokens == 0:
                log.warning("No tokens found in response, skipping cost update")
                return body
            
            # Рассчитать стоимость
            cost = calculate_cost(input_tokens, output_tokens, model_name)
            
            # Проверка на бесплатную модель
            if cost == 0.0:
                log.info(f"Model {model_name} is free, no cost update")
                return body
            
            # Обновить расходы
            request_id = body.get("id", None)
            update_user_spending(user_id, cost, model_name, input_tokens, output_tokens, request_id)
            
            log.info(f"Recorded: {user_id} spent ${cost:.6f} on {model_name}")
            
        except Exception as e:
            log.error(f"Error in outlet: {e}")
        
        return body

