# Yandex.Disk API Tests

Автотесты для REST API Яндекс.Диска с использованием Python, pytest и requests.

## 📋Требования

- Python 3.8+
- OAuth окен Яндекс.Диска

## 🔧Установка

1.Клонируйте репозиторий:
```bash
git clone <https://github.com/slayth3dragon/yandex-disk-api-tests>
cd yandex-disk-api-tests
```
2.Установите зависимости:
```bash
pip install -r requirements.txt
```
3.Настройте OAuth токен:

Получение OAuth токена через Полигон

Перейдите на Полигон Яндекс.Диска

Авторизуйтесь под тестовым пользователем

Скопируйте OAuth токен из интерфейса полигона

Или через переменную окружения:
```bash
# Linux/Mac
export YANDEX_DISK_TOKEN="your_oauth_token_here"

# Windows
set YANDEX_DISK_TOKEN=your_oauth_token_here
```
или вставьте свой токен в .env
