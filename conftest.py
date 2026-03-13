import pytest
import os
import time
from config import Config
from utils.api_client import YandexDiskClient


@pytest.fixture(scope="session")
def api_client():
    """Фикстура для создания клиента API"""
    if not Config.validate_token():
        pytest.skip("OAuth токен не настроен. Установите переменную окружения YANDEX_DISK_TOKEN")

    client = YandexDiskClient()

    # Очистка ПЕРЕД тестами - удаляем старые тестовые данные
    test_paths = [
        Config.TEST_FOLDER_PATH,
        "disk:/test_move_folder"
    ]

    for path in test_paths:
        try:
            if client.resource_exists(path):
                client.delete_resource(path, permanently=True)
                time.sleep(1)  # Дать время на удаление
        except Exception:
            pass

    yield client

    # Cleanup после всех тестов
    for path in test_paths:
        try:
            if client.resource_exists(path):
                client.delete_resource(path, permanently=True)
        except Exception:
            pass


@pytest.fixture(scope="function")
def test_folder_path():
    """Путь к тестовой папке"""
    return Config.TEST_FOLDER_PATH


@pytest.fixture(scope="function")
def test_file_path():
    """Путь к тестовому файлу"""
    return Config.TEST_FILE_PATH


@pytest.fixture(scope="session")
def test_file_content():
    """Содержимое тестового файла"""
    return "Test content for Yandex.Disk API automation tests"


@pytest.fixture(scope="session")
def create_test_file(tmp_path_factory, test_file_content):
    """Создать тестовый файл для загрузки"""
    test_dir = tmp_path_factory.mktemp("test_data")
    test_file = test_dir / Config.TEST_FILE_NAME
    test_file.write_text(test_file_content)
    return str(test_file)


@pytest.fixture(scope="function")
def cleanup_folder(api_client, test_folder_path):
    """Фикстура для очистки тестовой папки после теста"""
    yield

    # Удаляем тестовую папку после каждого теста
    try:
        if api_client.resource_exists(test_folder_path):
            api_client.delete_resource(test_folder_path, permanently=True)
            time.sleep(0.5)
    except Exception:
        pass