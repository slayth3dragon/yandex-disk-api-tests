import requests
import time
from typing import Optional, Dict, Any
from config import Config


class YandexDiskClient:
    """Клиент для работы с Yandex.Disk API"""

    def __init__(self, oauth_token: str = None):
        self.token = oauth_token or Config.OAUTH_TOKEN
        self.base_url = "https://cloud-api.yandex.net/v1"
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"OAuth {self.token}"
        })

    def _request(self, method: str, endpoint: str, max_retries: int = 3, **kwargs) -> requests.Response:
        """Выполняет HTTP запрос с повторными попытками при блокировке"""
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", Config.REQUEST_TIMEOUT)

        for attempt in range(max_retries):
            response = self.session.request(method, url, **kwargs)

            # Если ресурс заблокирован - ждем и пробуем снова
            if response.status_code == 423 and attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # Exponential backoff
                continue

            return response

        return response

    # ==================== GET методы ====================

    def get_disk_info(self) -> requests.Response:
        """Получить информацию о диске пользователя"""
        return self._request("GET", "/disk")

    def get_resource(self, path: str) -> requests.Response:
        """Получить метаинформацию о файле или папке"""
        return self._request("GET", "/disk/resources", params={"path": path})

    def get_files_list(self, path: str = "disk:/") -> requests.Response:
        """Получить список файлов в папке"""
        return self._request("GET", "/disk/resources", params={
            "path": path,
            "limit": 100
        })

    def get_last_uploaded(self) -> requests.Response:
        """Получить список последних загруженных файлов"""
        return self._request("GET", "/disk/resources/last-uploaded", params={"limit": 10})

    def get_trash(self) -> requests.Response:
        return self._request("GET", "/disk/trash")

    # ==================== POST методы ====================

    def get_upload_url(self, path: str, overwrite: bool = False) -> requests.Response:
        """
        Получить URL для загрузки файла
        """
        clean_path = path.replace("disk:/", "/") if path.startswith("disk:/") else path
        return self._request("GET", "/disk/resources/upload", params={
            "path": clean_path,
            "overwrite": str(overwrite).lower()
        })

    def upload_file(self, file_path: str, disk_path: str) -> requests.Response:
        """Загрузить файл на диск"""
        upload_response = self.get_upload_url(disk_path, overwrite=True)
        upload_response.raise_for_status()
        upload_data = upload_response.json()
        upload_url = upload_data.get("href")

        if not upload_url:
            raise ValueError(f"Не получен URL для загрузки. Ответ API: {upload_data}")

        with open(file_path, "rb") as f:
            upload_result = requests.put(
                upload_url,
                data=f,
                timeout=Config.UPLOAD_TIMEOUT,
                headers={"Content-Type": "application/octet-stream"}
            )

        return upload_result

    def copy_resource(self, from_path: str, to_path: str) -> requests.Response:
        """Копировать файл или папку"""
        return self._request("POST", "/disk/resources/copy", params={
            "from": from_path,
            "path": to_path
        })

    def move_resource(self, from_path: str, to_path: str) -> requests.Response:
        """Переместить файл или папку"""
        return self._request("POST", "/disk/resources/move", params={
            "from": from_path,
            "path": to_path
        })

    # ==================== PUT методы ====================

    def create_folder(self, path: str) -> requests.Response:
        """Создать папку"""
        return self._request("PUT", "/disk/resources", params={"path": path})

    def get_folder_info(self, path: str) -> requests.Response:
        """Получить информацию о папке после создания"""
        return self.get_resource(path)

    def publish_resource(self, path: str) -> requests.Response:
        """Опубликовать ресурс (сделать публичным)"""
        return self._request("PUT", "/disk/resources/publish", params={"path": path})

    def unpublish_resource(self, path: str) -> requests.Response:
        """Убрать публикацию ресурса"""
        return self._request("PUT", "/disk/resources/unpublish", params={"path": path})

    # ==================== DELETE методы ====================

    def delete_resource(self, path: str, permanently: bool = False) -> requests.Response:
        """Удалить файл или папку"""
        return self._request("DELETE", "/disk/resources", params={
            "path": path,
            "permanently": str(permanently).lower()
        })

    def clean_trash(self) -> requests.Response:
        """Очистить корзину"""
        return self._request("DELETE", "/disk/trash")

    # ==================== Вспомогательные методы ====================

    def resource_exists(self, path: str) -> bool:
        """Проверить существование ресурса"""
        response = self.get_resource(path)
        return response.status_code == 200

    def ensure_folder_clean(self, folder_path: str):
        """Удалить папку если существует, для чистой тестовой среды"""
        if self.resource_exists(folder_path):
            try:
                self.delete_resource(folder_path, permanently=True)
                time.sleep(1)  # Дать время на удаление
            except Exception:
                pass

    def wait_for_resource_unlocked(self, path: str, max_attempts: int = 5) -> bool:
        """Ждать пока ресурс разблокируется"""
        for _ in range(max_attempts):
            response = self.get_resource(path)
            if response.status_code != 423:
                return True
            time.sleep(2)
        return False