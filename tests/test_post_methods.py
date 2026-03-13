import pytest
import time
from config import Config


@pytest.mark.smoke
@pytest.mark.api
class TestPostMethods:
    """Тесты для POST методов Yandex.Disk API"""

    def test_get_upload_url(self, api_client, test_file_path, cleanup_folder):
        """Проверка получения URL для загрузки"""
        # Сначала создаем папку
        api_client.create_folder(Config.TEST_FOLDER_PATH)
        time.sleep(1)

        response = api_client.get_upload_url(test_file_path)

        assert response.status_code == 200, f"Expected 200, got {response.status_code}"

        data = response.json()
        assert "href" in data, "Response should contain upload URL"
        assert data["href"].startswith("https://"), "URL should be valid HTTPS"

    def test_upload_file(self, api_client, test_file_path, create_test_file, cleanup_folder):
        """Проверка загрузки файла"""
        # Создаем папку
        api_client.create_folder(Config.TEST_FOLDER_PATH)
        time.sleep(1)

        # Загружаем файл
        response = api_client.upload_file(create_test_file, Config.TEST_FILE_PATH)

        assert response.status_code in [201, 200], f"Expected 201 or 200, got {response.status_code}"

        # Проверяем, что файл существует
        time.sleep(1)
        file_info = api_client.get_resource(Config.TEST_FILE_PATH)
        assert file_info.status_code == 200, "File should exist after upload"

    def test_copy_resource(self, api_client, test_file_path, create_test_file, cleanup_folder):
        """Проверка копирования ресурса"""
        # Создаем папку и загружаем файл
        api_client.create_folder(Config.TEST_FOLDER_PATH)
        time.sleep(1)
        api_client.upload_file(create_test_file, Config.TEST_FILE_PATH)
        time.sleep(1)

        # Копируем файл
        copy_path = f"disk:/{Config.TEST_FOLDER_NAME}/copied_file.txt"
        response = api_client.copy_resource(Config.TEST_FILE_PATH, copy_path)

        assert response.status_code in [201, 200], f"Expected 201 or 200, got {response.status_code}"

        # Проверяем, что копия существует
        time.sleep(1)
        copy_info = api_client.get_resource(copy_path)
        assert copy_info.status_code == 200, "Copied file should exist"

    def test_move_resource(self, api_client, test_file_path, create_test_file, cleanup_folder):
        """Проверка перемещения ресурса"""
        # Создаем две папки
        api_client.create_folder(Config.TEST_FOLDER_PATH)
        move_folder_path = "disk:/test_move_folder"
        api_client.create_folder(move_folder_path)
        time.sleep(1)

        # Загружаем файл
        api_client.upload_file(create_test_file, Config.TEST_FILE_PATH)
        time.sleep(1)

        # Перемещаем файл
        move_path = f"{move_folder_path}/moved_file.txt"
        response = api_client.move_resource(Config.TEST_FILE_PATH, move_path)

        assert response.status_code in [201, 200], f"Expected 201 or 200, got {response.status_code}"

        # Проверяем, что файл перемещен
        time.sleep(1)
        moved_info = api_client.get_resource(move_path)
        assert moved_info.status_code == 200, "Moved file should exist"

        # Очищаем дополнительную папку
        try:
            api_client.delete_resource(move_folder_path, permanently=True)
        except Exception:
            pass