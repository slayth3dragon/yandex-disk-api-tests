import pytest
import time
from config import Config


@pytest.mark.smoke
@pytest.mark.api
class TestPutMethods:
    """Тесты для PUT методов Yandex.Disk API"""

    def test_create_folder(self, api_client, test_folder_path, cleanup_folder):
        """Проверка создания папки"""
        # Ждем если папка заблокирована
        api_client.wait_for_resource_unlocked(test_folder_path)

        # Создаем папку
        create_response = api_client.create_folder(test_folder_path)

        # PUT может вернуть 201, 200 или 409 (если уже существует)
        assert create_response.status_code in [201, 200, 409], \
            f"Expected 201/200/409, got {create_response.status_code}"

        # Проверяем, что папка существует через GET
        time.sleep(1)  # Дать время на создание
        folder_info = api_client.get_folder_info(test_folder_path)
        assert folder_info.status_code == 200, "Folder should exist after creation"

        data = folder_info.json()
        assert data.get("type") == "dir", "Created resource should be a directory"
        assert data.get("path") == test_folder_path, "Path should match"

    def test_create_folder_already_exists(self, api_client, test_folder_path, cleanup_folder):
        """Проверка создания существующей папки"""
        # Создаем папку первый раз
        api_client.create_folder(test_folder_path)
        time.sleep(1)

        # Пытаемся создать снова
        response = api_client.create_folder(test_folder_path)

        # Может вернуть 409 (Conflict) или 200 (если папка уже есть)
        assert response.status_code in [409, 200], f"Expected 409 or 200, got {response.status_code}"

    def test_publish_resource(self, api_client, test_folder_path, cleanup_folder):
        """Проверка публикации ресурса"""
        # Сначала создаем папку
        api_client.create_folder(test_folder_path)
        time.sleep(1)  # Дать время на создание

        # Публикуем
        response = api_client.publish_resource(test_folder_path)

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        # Проверяем публикацию через GET ресурса
        time.sleep(1)
        resource_info = api_client.get_resource(test_folder_path)
        data = resource_info.json()

        # Проверяем наличие public_url или public_key в информации о ресурсе
        has_public_url = data.get("public_url") is not None
        has_public_key = data.get("public_key") is not None

        assert has_public_url or has_public_key, \
            f"Should contain public_url or public_key. Response: {data}"

    def test_unpublish_resource(self, api_client, test_folder_path, cleanup_folder):
        """Проверка отмены публикации ресурса"""
        # Создаем и публикуем папку
        api_client.create_folder(test_folder_path)
        time.sleep(1)
        api_client.publish_resource(test_folder_path)
        time.sleep(1)

        # Убираем публикацию
        response = api_client.unpublish_resource(test_folder_path)

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        # Проверяем что публикация убрана
        time.sleep(1)
        resource_info = api_client.get_resource(test_folder_path)
        data = resource_info.json()

        # public_url должен быть None после отмены публикации
        assert data.get("public_url") is None, "public_url should be None after unpublish"