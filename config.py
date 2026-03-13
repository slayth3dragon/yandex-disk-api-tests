import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Конфигурация для тестов Yandex.Disk API"""

    # Базовый URL API
    BASE_URL = "https://cloud-api.yandex.net/v1"

    # OAuth токен (получается через полигон или OAuth flow)
    OAUTH_TOKEN = os.getenv("YANDEX_DISK_TOKEN", "")

    # Таймауты
    REQUEST_TIMEOUT = 30
    UPLOAD_TIMEOUT = 120

    # Тестовые пути
    TEST_FOLDER_NAME = "test_api_folder"
    TEST_FILE_NAME = "test_file.txt"
    TEST_FOLDER_PATH = f"disk:/{TEST_FOLDER_NAME}"
    TEST_FILE_PATH = f"disk:/{TEST_FOLDER_NAME}/{TEST_FILE_NAME}"

    # Заголовки по умолчанию
    HEADERS = {
        "Authorization": f"OAuth {OAUTH_TOKEN}",
        "Content-Type": "application/json"
    }

    @classmethod
    def get_auth_headers(cls):
        """Возвращает заголовки с авторизацией"""
        return {
            "Authorization": f"OAuth {cls.OAUTH_TOKEN}",
            "Content-Type": "application/json"
        }

    @classmethod
    def validate_token(cls) -> bool:
        """Проверяет наличие токена"""
        return bool(cls.OAUTH_TOKEN and cls.OAUTH_TOKEN != "")