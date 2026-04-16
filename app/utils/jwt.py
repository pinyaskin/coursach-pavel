"""
Утилиты для работы с JWT токенами.
"""

from datetime import datetime, timedelta
from typing import Optional

from jose import jwt, JWTError

from app.config import config


# Настройки JWT
JWT_SECRET_KEY = config.jwt.get("secret_key", "secret")
JWT_ALGORITHM = config.jwt.get("algorithm", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = config.jwt.get("access_token_expire_minutes", 60)
REFRESH_TOKEN_EXPIRE_DAYS = config.jwt.get("refresh_token_expire_days", 7)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Создание access токена.
    
    Args:
        data: Данные для кодирования (обычно sub=email, role)
        expires_delta: Время жизни токена (опционально)
        
    Returns:
        JWT токен
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    })
    
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_refresh_token(data: dict) -> str:
    """
    Создание refresh токена.
    
    Args:
        data: Данные для кодирования (обычно sub=email)
        
    Returns:
        JWT токен
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    """
    Декодирование JWT токена.
    
    Args:
        token: JWT токен
        
    Returns:
        Данные токена или None если токен невалиден
    """
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return payload
    except JWTError:
        return None


def verify_access_token(token: str) -> Optional[dict]:
    """
    Проверка access токена.
    
    Args:
        token: JWT токен
        
    Returns:
        Данные токена или None если токен невалиден или истек
    """
    payload = decode_token(token)
    
    if payload is None:
        return None
    
    if payload.get("type") != "access":
        return None
    
    return payload


def verify_refresh_token(token: str) -> Optional[dict]:
    """
    Проверка refresh токена.
    
    Args:
        token: JWT токен
        
    Returns:
        Данные токена или None если токен невалиден или истек
    """
    payload = decode_token(token)
    
    if payload is None:
        return None
    
    if payload.get("type") != "refresh":
        return None
    
    return payload
