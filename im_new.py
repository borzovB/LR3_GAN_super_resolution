# import requests
# from bs4 import BeautifulSoup
#
# query = 'cat_image'
# url = f'https://yandex.ru/images/search?text={query}'
#
# response = requests.get(url)
#
# soup = BeautifulSoup(response.text, 'html.parser')
#
# image_links = []
#
# for img in soup.find_all('img'):
#     src = img.get('src')
#     if src and src.startswith('http'):
#         image_links.append(src)
#
# print(image_links[:10])

# url = str(input())
# name = str(input())
# img = requests.get(url)
# img_option = open(name + '.jgp', 'wb')
# img_option.write(img.content)
# img_option.close()

import requests
import os

def get_cat_urls(api_key=None, count=10):
    """Возвращает список URL котиков."""
    url = "https://api.thecatapi.com/v1/images/search"
    headers = {"x-api-key": api_key} if api_key else {}
    params = {"limit": count, "size": "full"}
    resp = requests.get(url, headers=headers, params=params)
    resp.raise_for_status()
    data = resp.json()
    return [item['url'] for item in data if 'url' in item]

def download_image(url, filename, folder="downloads"):
    """Скачивает одно изображение по URL."""
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, filename)
    resp = requests.get(url, stream=True)
    resp.raise_for_status()
    with open(path, 'wb') as f:
        for chunk in resp.iter_content(8192):
            f.write(chunk)
    print(f"Сохранено: {path}")

# Получаем 10 URL котиков
urls = get_cat_urls(count=10)   # можно добавить api_key="ваш_ключ"
for i, img_url in enumerate(urls, 1):
    # Определяем расширение из URL
    ext = img_url.split('.')[-1].split('?')[0]
    if ext.lower() not in ['jpg', 'jpeg', 'png', 'gif']:
        ext = 'jpg'
    filename = f"cat_{i}.{ext}"
    download_image(img_url, filename)