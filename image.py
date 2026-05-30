# pip install duckduckgo-search pillow
from duckduckgo_search import DDGS
from pathlib import Path
import requests
from PIL import Image
from io import BytesIO
import time


def download_images_ddg(query: str, save_dir: Path, limit: int = 50):
    save_dir.mkdir(parents=True, exist_ok=True)

    with DDGS() as ddgs:
        results = list(ddgs.images(
            keywords=query,
            max_results=limit,
            region="ru-ru",
            safesearch="moderate"
        ))

    for i, result in enumerate(results):
        try:
            img_url = result.get("image")
            if not img_url or not img_url.startswith("http"):
                continue

            response = requests.get(img_url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            response.raise_for_status()

            # Проверка: это действительно изображение?
            img = Image.open(BytesIO(response.content))
            img.verify()

            # Определяем расширение
            ext = img.format.lower() if img.format else "jpg"
            file_path = save_dir / f"{i}.{ext}"

            # Перезаписываем для сохранения
            img = Image.open(BytesIO(response.content))
            if img.mode in ("RGBA", "P"):
                img = img.convert("RGB")
            img.save(file_path)
            print(f"✓ Скачано: {file_path.name}")

        except Exception as e:
            print(f"✗ Ошибка {img_url}: {e}")


start = time.perf_counter()
# Использование
download_images_ddg("фото котов и кошек на фонах", Path("dataset/cats"), limit=50)

# --- конец ---
elapsed = time.perf_counter() - start  # секунды

# Переводим в часы, минуты, секунды
hours = int(elapsed // 3600)
minutes = int((elapsed % 3600) // 60)
seconds = elapsed % 60

print(f"Время: {hours} ч {minutes} мин {seconds:.2f} сек")