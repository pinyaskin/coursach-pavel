"""
Модуль конфигурации приложения.
Загружает настройки из файла config.yaml
"""

import yaml
from pathlib import Path
from typing import Optional


class Config:
    """Класс конфигурации приложения"""

    def __init__(self, config_path: Optional[str] = None):
        """
        Инициализация конфигурации.

        Args:
            config_path: Путь к файлу конфигурации. По умолчанию config.yaml в корне проекта.
        """
        if config_path is None:
            # Ищем config.yaml в корне проекта
            config_path = Path(__file__).parent.parent / "config.yaml"

        self.config_path = Path(config_path)
        self._config_data = self._load_config()

    def _load_config(self) -> dict:
        """Загрузка конфигурации из YAML файла"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    @property
    def app(self) -> dict:
        """Настройки приложения"""
        return self._config_data.get("app", {})

    @property
    def database(self) -> dict:
        """Настройки базы данных"""
        return self._config_data.get("database", {})

    @property
    def jwt(self) -> dict:
        """JWT настройки"""
        return self._config_data.get("jwt", {})

    @property
    def employees_auth(self) -> list:
        """Сотрудники для аутентификации"""
        return self._config_data.get("employees_auth", [])

    @property
    def logging(self) -> dict:
        """Настройки логирования"""
        return self._config_data.get("logging", {})

    @property
    def cors(self) -> dict:
        """CORS настройки"""
        return self._config_data.get("cors", {})

    def get_employee_by_email(self, email: str) -> Optional[dict]:
        """
        Поиск сотрудника по email в конфигурации.

        Args:
            email: Email сотрудника

        Returns:
            Данные сотрудника или None
        """
        for employee in self.employees_auth:
            if employee.get("email") == email:
                return employee
        return None


# Глобальный экземляр конфигурации
config = Config()
