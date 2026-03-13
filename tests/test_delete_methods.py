import pytest
import time
from config import Config


@pytest.mark.smoke
@pytest.mark.api
class TestDeleteMethods:
    """Тесты для DELETE методов Yandex.Disk API"""

    def test_delete_folder(self, api_client, test_folder_path):
        """Проверка удаления папки (в корзину)"""
        api_client.create_folder(test_folder_path)
        time.sleep(1)

        response = api_client.delete_resource(test_folder_path, permanently=False)
        assert response.status_code in [204, 202, 200]

        time.sleep(1)
        root_files = api_client.get_files_list()
        items = root_files.json().get("_embedded", {}).get("items", [])
        folder_names = [item.get("name") for item in items]

        assert Config.TEST_FOLDER_NAME not in folder_names

    def test_delete_file(self, api_client, test_file_path, create_test_file):
        """Проверка удаления файла (в корзину)"""
        api_client.create_folder(Config.TEST_FOLDER_PATH)
        time.sleep(1)
        api_client.upload_file(create_test_file, test_file_path)
        time.sleep(1)

        response = api_client.delete_resource(test_file_path, permanently=False)
        assert response.status_code in [204, 202, 200]

        time.sleep(1)
        folder_files = api_client.get_files_list(Config.TEST_FOLDER_PATH)
        items = folder_files.json().get("_embedded", {}).get("items", [])
        file_names = [item.get("name") for item in items]

        assert Config.TEST_FILE_NAME not in file_names

    def test_delete_nonexistent_resource(self, api_client):
        """Проверка удаления несуществующего ресурса"""
        response = api_client.delete_resource("disk:/nonexistent_12345")
        assert response.status_code == 404

    def test_delete_permanently(self, api_client, test_folder_path):
        """Проверка безвозвратного удаления"""
        api_client.create_folder(test_folder_path)
        time.sleep(1)

        response = api_client.delete_resource(test_folder_path, permanently=True)
        assert response.status_code in [204, 202, 200]

        time.sleep(1)
        check_response = api_client.get_resource(test_folder_path)
        assert check_response.status_code == 404