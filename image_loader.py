import requests
import os
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def download_image(url, filepath, max_retries=3):
    """
    Скачивает изображение по URL с повторными попытками.
    Возвращает True при успехе, иначе False.
    """
    # Настройка повторных попыток для сессии
    retry_strategy = Retry(
        total=max_retries,
        backoff_factor=1,  # пауза 1, 2, 4 секунды между попытками
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"]
    )
    adapter = HTTPAdapter(max_retries=retry_strategy)
    with requests.Session() as session:
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        try:
            # timeout: (connect, read) – даём достаточно времени на скачивание
            response = session.get(url, timeout=(5, 30), stream=True)
            response.raise_for_status()
            # Проверяем, что это действительно изображение
            content_type = response.headers.get('Content-Type', '')
            if not content_type.startswith('image/'):
                print(f"Предупреждение: {url} не похож на изображение (Content-Type: {content_type})")
                return False
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            print(f"✅ Сохранено: {filepath} ({os.path.getsize(filepath)} байт)")
            return True
        except requests.exceptions.RequestException as e:
            print(f"❌ Ошибка при скачивании {url}: {e}")
            return False

def get_cat_url(api_key=None):
    """
    Получает URL одного случайного кота через The Cat API.
    Если api_key не указан, работает в публичном режиме (без ключа).
    """
    url = "https://api.thecatapi.com/v1/images/search"
    headers = {"x-api-key": api_key} if api_key else {}
    params = {"limit": 1, "size": "full"}
    try:
        response = requests.get(url, headers=headers, params=params, timeout=(5, 10))
        if response.status_code != 200:
            print(f"Ошибка API: {response.status_code}")
            return None
        data = response.json()
        if not data:
            print("API вернул пустой ответ")
            return None
        img_url = data[0].get('url')
        if not img_url:
            print("В ответе нет поля 'url'")
            return None
        return img_url
    except requests.exceptions.RequestException as e:
        print(f"Ошибка запроса к API: {e}")
        return None

def download_cats(count=10, api_key=None, save_folder="cats"):
    """
    Скачивает указанное количество изображений котиков.
    """
    os.makedirs(save_folder, exist_ok=True)
    downloaded = 0
    attempt = 0
    max_total_attempts = count * 2  # запас попыток на случай ошибок

    while downloaded < count and attempt < max_total_attempts:
        attempt += 1
        print(f"\nПопытка {attempt}: получаем URL котика...")
        img_url = get_cat_url(api_key)
        if not img_url:
            print("Не удалось получить URL, повтор через 1 секунду...")
            time.sleep(1)
            continue

        # Генерируем имя файла
        ext = img_url.split('.')[-1].split('?')[0]
        if ext.lower() not in ['jpg', 'jpeg', 'png', 'gif']:
            ext = 'jpg'
        filename = f"cat_{downloaded+1}.{ext}"
        filepath = os.path.join(save_folder, filename)

        if download_image(img_url, filepath):
            downloaded += 1
        else:
            print("Повторная попытка для этого котика...")
            time.sleep(1)
        # Небольшая пауза между запросами, чтобы не нагружать API
        time.sleep(0.5)

    print(f"\n🎉 Завершено! Скачано {downloaded} из {count} котиков в папку '{save_folder}'")

# ========== Запуск ==========
if __name__ == "__main__":
    # Укажите ваш API-ключ, если есть (можно получить бесплатно на thecatapi.com)
    # Если ключа нет, просто оставьте None – будет работать в публичном режиме,
    # но скорость может быть ниже, и некоторые запросы могут не сработать.
    MY_API_KEY = None   # замените на "ваш_ключ" при наличии

    download_cats(count=10, api_key=MY_API_KEY, save_folder="my_cats")