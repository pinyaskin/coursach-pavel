"""
Pydantic схемы для токенов.
"""

from typing import Optional

from pydantic import BaseModel


class Token(BaseModel):
    """Ответ с токенами"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: str
    user_type: str  # 'customer' или 'employee'


class TokenData(BaseModel):
    """Данные из токена"""
    email: Optional[str] = None
    role: Optional[str] = None
    user_type: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    """Запрос на обновление токена"""
    refresh_token: str
