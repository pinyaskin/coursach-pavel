"""
Утилиты безопасности.
Хеширование паролей с помощью argon2.
"""

from passlib.context import CryptContext


# Контекст для хеширования паролей
pwd_context = CryptContext(
    schemes=["argon2"],
    deprecated="auto",
    argon2__rounds=3,
    argon2__salt_size=16,
    argon2__memory_cost=65536,
)


def hash_password(password: str) -> str:
    """
    Хеширование пароля.

    Args:
        password: Пароль в открытом виде

    Returns:
        Хешированный пароль
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверка пароля.

    Args:
        plain_password: Пароль в открытом виде
        hashed_password: Хешированный пароль

    Returns:
        True если пароль совпадает
    """
    return pwd_context.verify(plain_password, hashed_password)
