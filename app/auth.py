import uuid
import time
from typing import Optional, Tuple, Dict, Any
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from fastapi import HTTPException, status

from .config import config

# Инициализация serializer
serializer = URLSafeTimedSerializer(config.SECRET_KEY)

# Хранилище для простых сессий (задание 5.1)
simple_sessions: Dict[str, Dict[str, Any]] = {}


def verify_user(username: str, password: str) -> Optional[Dict[str, Any]]:
    """Проверка учетных данных"""
    from .config import config
    user = config.TEST_USERS.get(username)
    if user and user["password"] == password:
        # Генерируем user_id при первом запросе
        if "user_id" not in user:
            user["user_id"] = str(uuid.uuid4())
        return user
    return None


def get_user_by_id(user_id: str) -> Optional[Dict[str, Any]]:
    """Получить пользователя по ID"""
    from .config import config
    for user_data in config.TEST_USERS.values():
        if user_data.get("user_id") == user_id:
            return user_data
    return None


# ==================== Задание 5.1 ====================
def create_simple_session(user_id: str, username: str) -> str:
    """Создание простой сессии"""
    session_token = str(uuid.uuid4())
    simple_sessions[session_token] = {
        "user_id": user_id,
        "username": username,
        "created_at": time.time()
    }
    return session_token


def verify_simple_session(token: str) -> Optional[Dict[str, Any]]:
    """Проверка простой сессии"""
    return simple_sessions.get(token)


def delete_simple_session(token: str):
    """Удаление простой сессии"""
    if token in simple_sessions:
        del simple_sessions[token]


# ==================== Задание 5.2 ====================
def create_signed_token(user_id: str) -> str:
    """Создание подписанного токена"""
    data = {"user_id": user_id, "nonce": str(uuid.uuid4())[:8]}
    return serializer.dumps(data)


def verify_signed_token(token: str) -> Dict[str, Any]:
    """Проверка подписанного токена"""
    try:
        return serializer.loads(token, max_age=3600)
    except SignatureExpired:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Session expired"}
        )
    except BadSignature:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"message": "Invalid signature"}
        )


# ==================== Задание 5.3 ====================
def create_timestamp_token(user_id: str, timestamp: Optional[int] = None) -> str:
    """Создание токена с временной меткой"""
    if timestamp is None:
        timestamp = int(time.time())
    
    data = f"{user_id}.{timestamp}"
    signature = serializer.dumps(data)[-20:]
    return f"{user_id}.{timestamp}.{signature}"


def verify_timestamp_token(token: str) -> Tuple[str, int]:
    """Проверка токена с временной меткой"""
    try:
        parts = token.split('.')
        if len(parts) != 3:
            raise BadSignature()
        
        user_id, ts_str, signature = parts
        timestamp = int(ts_str)
        
        expected = f"{user_id}.{timestamp}"
        expected_sig = serializer.dumps(expected)[-20:]
        
        if signature != expected_sig:
            raise BadSignature()
        
        return user_id, timestamp
    except:
        raise BadSignature()


def check_session_state(last_activity: int) -> Tuple[bool, bool]:
    """Проверка состояния сессии"""
    now = int(time.time())
    elapsed = now - last_activity
    
    if elapsed >= 300:  # 5 минут
        return False, False
    if elapsed >= 180:  # 3 минуты
        return True, True
    return True, False