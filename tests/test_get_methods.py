import pytest
from config import Config


@pytest.mark.smoke
@pytest.mark.api
class TestGetMethods:
    """Тесты для GET методов Yandex.Disk API"""

    def test_get_disk_info(self, api_client):
        """Проверка получения информации о диске"""
        response = api_client.get_disk_info()

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "total_space" in data, "Response should contain total_space"
        assert "used_space" in data, "Response should contain used_space"
        assert "user" in data, "Response should contain user info"

    def test_get_root_folder(self, api_client):
        """Проверка получения информации о корневой папке"""
        response = api_client.get_resource("disk:/")

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert data.get("type") == "dir", "Root should be a directory"
        assert data.get("path") == "disk:/", "Path should be disk:/"

    def test_get_files_list(self, api_client):
        """Проверка получения списка файлов"""
        response = api_client.get_files_list()

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "_embedded" in data, "Response should contain embedded items"
        assert "items" in data.get("_embedded", {}), "Should contain items list"

    def test_get_last_uploaded(self, api_client):
        """Проверка получения последних загруженных файлов"""
        response = api_client.get_last_uploaded()

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        # API может возвращать items напрямую или через _embedded
        if "_embedded" in data:
            assert "items" in data["_embedded"], "Should contain items list"
        else:
            # Новый формат ответа - items напрямую
            assert "items" in data, "Response should contain items array"

    def test_get_nonexistent_resource(self, api_client):
        """Проверка получения несуществующего ресурса"""
        response = api_client.get_resource("disk:/nonexistent_folder_12345")

        assert response.status_code == 404, f"Expected 404, got {response.status_code}"