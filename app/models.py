from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List, Dict, Any
import re
from datetime import datetime


# ==================== Задание 3.1 ====================
class UserCreate(BaseModel):
    """Модель для создания пользователя"""
    name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    age: Optional[int] = Field(None, ge=1, le=150)
    is_subscribed: Optional[bool] = False
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "Alice",
                "email": "alice@example.com",
                "age": 30,
                "is_subscribed": True
            }
        }


class UserResponse(BaseModel):
    """Ответ с данными пользователя"""
    name: str
    email: str
    age: Optional[int] = None
    is_subscribed: bool = False


# ==================== Задание 3.2 ====================
class Product(BaseModel):
    """Модель продукта"""
    product_id: int
    name: str
    category: str
    price: float


# ==================== Задания 5.1-5.3 ====================
class LoginData(BaseModel):
    """Данные для входа"""
    username: str
    password: str


class ProfileResponse(BaseModel):
    """Ответ с профилем пользователя"""
    user_id: str
    username: str
    full_name: str
    email: str
    session_status: Optional[str] = None


class SessionInfo(BaseModel):
    """Информация о сессии"""
    user_id: str
    last_activity: int
    current_time: int
    elapsed_seconds: int
    elapsed_minutes: float
    is_valid: bool
    need_refresh: bool
    expires_in: int


# ==================== Задание 5.4 ====================
class CommonHeaders(BaseModel):
    """Модель для обработки заголовков"""
    user_agent: str = Field(..., alias="user-agent")
    accept_language: str = Field(..., alias="accept-language")
    
    @validator('accept_language')
    def validate_accept_language(cls, v):
        if not re.match(r'^[a-zA-Z\-,;=0-9.]+$', v):
            raise ValueError('Неверный формат заголовка Accept-Language')
        return v
    
    class Config:
        populate_by_name = True


class InfoResponse(BaseModel):
    """Ответ для маршрута /info"""
    message: str
    headers: Dict[str, str]
    server_time: str