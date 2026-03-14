from fastapi import FastAPI, HTTPException, Path, Query, Request, Response, Depends, Header, status
from fastapi.responses import JSONResponse
from typing import Optional, List
from datetime import datetime
import time

from .models import (
    UserCreate, UserResponse, Product, LoginData, 
    ProfileResponse, SessionInfo, CommonHeaders, InfoResponse
)
from .products import get_product_by_id, search_products, get_all_products
from .auth import (
    verify_user, get_user_by_id,
    create_simple_session, verify_simple_session, delete_simple_session,
    create_signed_token, verify_signed_token,
    create_timestamp_token, verify_timestamp_token, check_session_state
)
from .config import config

# Создаем единое приложение
app = FastAPI(
    title="Контрольная работа №2",
    description="Единое FastAPI приложение для всех заданий (3.1, 3.2, 5.1, 5.2, 5.3, 5.4)",
    version="1.0.0"
)


# ==================== ЗАДАНИЕ 3.1 ====================
@app.post("/create_user", response_model=UserResponse, tags=["3.1 - Создание пользователя"])
async def create_user(user: UserCreate):
    """Создание пользователя с валидацией данных"""
    return user


# ==================== ЗАДАНИЕ 3.2 ====================
@app.get("/product/{product_id}", response_model=Product, tags=["3.2 - Продукты"])
async def get_product(
    product_id: int = Path(..., ge=1, description="ID продукта")
):
    """Получить продукт по ID"""
    product = get_product_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/products/search", response_model=List[Product], tags=["3.2 - Продукты"])
async def search_products_endpoint(
    keyword: str = Query(..., min_length=1),
    category: Optional[str] = None,
    limit: int = Query(10, ge=1, le=100)
):
    """Поиск продуктов по ключевому слову и категории"""
    return search_products(keyword, category, limit)


# ==================== ЗАДАНИЕ 5.1 ====================
@app.post("/login-simple", tags=["5.1 - Простая аутентификация"])
async def login_simple(response: Response, login_data: LoginData):
    """Вход с установкой простой cookie (без подписи)"""
    user = verify_user(login_data.username, login_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    session_token = create_simple_session(user["user_id"], user["username"])
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=config.COOKIE_HTTPONLY,
        max_age=3600,
        secure=config.COOKIE_SECURE,
        samesite=config.COOKIE_SAMESITE
    )
    return {"message": "Login successful", "username": user["username"]}


@app.get("/user", tags=["5.1 - Простая аутентификация"])
async def get_user(request: Request):
    """Получить информацию о пользователе (требуется аутентификация)"""
    token = request.cookies.get("session_token")
    if not token:
        return JSONResponse(status_code=401, content={"message": "Unauthorized"})
    
    session = verify_simple_session(token)
    if not session:
        return JSONResponse(status_code=401, content={"message": "Unauthorized"})
    
    user = get_user_by_id(session["user_id"])
    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "full_name": user["full_name"],
        "email": user["email"]
    }


# ==================== ЗАДАНИЕ 5.2 ====================
@app.post("/login-signed", tags=["5.2 - Аутентификация с подписью"])
async def login_signed(response: Response, login_data: LoginData):
    """Вход с установкой подписанной cookie"""
    user = verify_user(login_data.username, login_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_signed_token(user["user_id"])
    
    response.set_cookie(
        key="session_token_signed",
        value=token,
        httponly=config.COOKIE_HTTPONLY,
        max_age=3600,
        secure=config.COOKIE_SECURE,
        samesite=config.COOKIE_SAMESITE
    )
    return {"message": "Login successful"}


@app.get("/profile-signed", tags=["5.2 - Аутентификация с подписью"])
async def profile_signed(request: Request):
    """Получить профиль (требуется подписанная cookie)"""
    token = request.cookies.get("session_token_signed")
    if not token:
        return JSONResponse(status_code=401, content={"message": "Unauthorized"})
    
    try:
        data = verify_signed_token(token)
        user = get_user_by_id(data["user_id"])
        return {
            "user_id": user["user_id"],
            "username": user["username"],
            "full_name": user["full_name"],
            "email": user["email"]
        }
    except HTTPException as e:
        return JSONResponse(status_code=e.status_code, content=e.detail)


# ==================== ЗАДАНИЕ 5.3 ====================
@app.post("/login-timestamp", tags=["5.3 - Динамическая сессия"])
async def login_timestamp(response: Response, login_data: LoginData):
    """Вход с установкой сессии с временной меткой"""
    user = verify_user(login_data.username, login_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    current_time = int(time.time())
    token = create_timestamp_token(user["user_id"], current_time)
    
    response.set_cookie(
        key="session_token_timestamp",
        value=token,
        httponly=config.COOKIE_HTTPONLY,
        max_age=config.SESSION_MAX_AGE,
        secure=config.COOKIE_SECURE,
        samesite=config.COOKIE_SAMESITE
    )
    return {
        "message": "Login successful",
        "login_time": current_time,
        "expires": current_time + config.SESSION_MAX_AGE
    }


@app.get("/profile-timestamp", tags=["5.3 - Динамическая сессия"])
async def profile_timestamp(request: Request, response: Response):
    """Профиль с динамическим продлением сессии"""
    token = request.cookies.get("session_token_timestamp")
    if not token:
        return JSONResponse(status_code=401, content={"message": "Unauthorized"})
    
    try:
        user_id, last_activity = verify_timestamp_token(token)
        is_valid, need_refresh = check_session_state(last_activity)
        
        if not is_valid:
            return JSONResponse(status_code=401, content={"message": "Session expired"})
        
        if need_refresh:
            current_time = int(time.time())
            new_token = create_timestamp_token(user_id, current_time)
            response.set_cookie(
                key="session_token_timestamp",
                value=new_token,
                httponly=config.COOKIE_HTTPONLY,
                max_age=config.SESSION_MAX_AGE,
                secure=config.COOKIE_SECURE,
                samesite=config.COOKIE_SAMESITE
            )
            status_msg = f"Session renewed until {current_time + config.SESSION_MAX_AGE}"
        else:
            status_msg = "Session active"
        
        user = get_user_by_id(user_id)
        return {
            "user_id": user_id,
            "username": user["username"],
            "full_name": user["full_name"],
            "email": user["email"],
            "session_status": status_msg
        }
    except:
        return JSONResponse(status_code=401, content={"message": "Invalid session"})


@app.get("/session-info", response_model=SessionInfo, tags=["5.3 - Динамическая сессия"])
async def session_info(request: Request):
    """Информация о текущей сессии"""
    token = request.cookies.get("session_token_timestamp")
    if not token:
        raise HTTPException(status_code=404, detail="No active session")
    
    try:
        user_id, last_activity = verify_timestamp_token(token)
        now = int(time.time())
        elapsed = now - last_activity
        is_valid, need_refresh = check_session_state(last_activity)
        
        return SessionInfo(
            user_id=user_id,
            last_activity=last_activity,
            current_time=now,
            elapsed_seconds=elapsed,
            elapsed_minutes=round(elapsed / 60, 1),
            is_valid=is_valid,
            need_refresh=need_refresh,
            expires_in=max(0, config.SESSION_MAX_AGE - elapsed) if is_valid else 0
        )
    except:
        raise HTTPException(status_code=401, detail="Invalid session")


# ==================== ЗАДАНИЕ 5.4 ====================
@app.get("/headers", tags=["5.4 - Работа с заголовками"])
async def get_headers(
    user_agent: Optional[str] = Header(None, alias="User-Agent"),
    accept_language: Optional[str] = Header(None, alias="Accept-Language")
):
    """Получить заголовки запроса"""
    if not user_agent or not accept_language:
        raise HTTPException(status_code=400, detail="Missing required headers")
    return {"User-Agent": user_agent, "Accept-Language": accept_language}


@app.get("/headers-model", tags=["5.4 - Работа с заголовками"])
async def get_headers_model(headers: CommonHeaders = Depends()):
    """Получить заголовки с валидацией через Pydantic"""
    return {"User-Agent": headers.user_agent, "Accept-Language": headers.accept_language}


@app.get("/info", response_model=InfoResponse, tags=["5.4 - Работа с заголовками"])
async def get_info(response: Response, headers: CommonHeaders = Depends()):
    """Получить информацию с заголовками и X-Server-Time"""
    current_time = datetime.now().isoformat()
    response.headers["X-Server-Time"] = current_time
    
    return InfoResponse(
        message="Добро пожаловать! Ваши заголовки успешно обработаны.",
        headers={
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language
        },
        server_time=current_time
    )


# ==================== ГЛАВНАЯ СТРАНИЦА ====================
@app.get("/", tags=["Главная"])
async def root():
    """Главная страница со списком всех эндпоинтов"""
    return {
        "message": "Контрольная работа №2 - Единое FastAPI приложение",
        "version": "1.0.0",
        "endpoints": {
            "3.1 - Создание пользователя": "POST /create_user",
            "3.2 - Продукты": ["GET /product/{id}", "GET /products/search"],
            "5.1 - Простая аутентификация": ["POST /login-simple", "GET /user"],
            "5.2 - Аутентификация с подписью": ["POST /login-signed", "GET /profile-signed"],
            "5.3 - Динамическая сессия": ["POST /login-timestamp", "GET /profile-timestamp", "GET /session-info"],
            "5.4 - Заголовки": ["GET /headers", "GET /headers-model", "GET /info"]
        },
        "test_users": {
            "user123": "password123",
            "admin": "admin123"
        },
        "docs": "/docs"
    }


# Для запуска: uvicorn app.main:app --reload