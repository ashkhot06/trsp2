import os
from typing import Dict, Any

class Config:
    """Конфигурация приложения"""
    
    # Секретный ключ для подписей
    SECRET_KEY = os.getenv("SECRET_KEY", "super-secret-key-2025-change-in-production")
    
    # Время жизни сессии (в секундах)
    SESSION_MAX_AGE = 300  # 5 минут
    SESSION_REFRESH_THRESHOLD = 180  # 3 минуты
    
    # Настройки cookie
    COOKIE_HTTPONLY = True
    COOKIE_SECURE = False  # В продакшене True
    COOKIE_SAMESITE = "lax"
    
    # Тестовые пользователи
    TEST_USERS = {
        "user123": {
            "username": "user123",
            "password": "password123",
            "full_name": "Test User",
            "email": "user@example.com"
        },
        "admin": {
            "username": "admin",
            "password": "admin123",
            "full_name": "Administrator",
            "email": "admin@example.com"
        }
    }

config = Config()