# image_fast.py
from ddgs import DDGS
from pathlib import Path
import requests
from PIL import Image
from io import BytesIO
import time
from concurrent.futures import ThreadPoolExecutor, as_completed


def download_single_image(i: int, result: dict, save_dir: Path) -> bool:
    try:
        img_url = result.get("image")
        if not img_url or not img_url.startswith("http"):
            return False

        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(img_url, timeout=10, headers=headers)
        response.raise_for_status()

        img = Image.open(BytesIO(response.content))
        img.verify()

        ext = img.format.lower() if img.format else "jpg"
        file_path = save_dir / f"{i:04d}.{ext}"

        img = Image.open(BytesIO(response.content))
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.save(file_path, quality=85)

        return True
    except:
        return False


def download_images_fast(query: str, save_dir: Path, limit: int = 50, max_workers: int = 8):
    """Быстрое скачивание с многопоточностью"""
    save_dir.mkdir(parents=True, exist_ok=True)

    print(f" Поиск: '{query}'")
    print(f" Загрузка {limit} изображений...")

    # Поиск
    with DDGS() as ddgs:
        results = list(ddgs.images(
            query=query,
            max_results=limit,
            region="ru-ru",
            safesearch="moderate"
        ))

    print(f" Найдено: {len(results)} изображений")
    print(f" Параллельная загрузка ({max_workers} потоков)...\n")

    # Параллельная загрузка
    success = 0
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(download_single_image, i, result, save_dir): i
            for i, result in enumerate(results)
        }

        for future in as_completed(futures):
            if future.result():
                success += 1
                i = futures[future]
                print(f"✓ [{success:02d}/{len(results)}] Загружено", end='\r')

    print(f"\n Готово! Успешно: {success}/{len(results)}")
    print(f" Папка: {save_dir.absolute()}")

start = time.perf_counter()
if __name__ == "__main__":
    download_images_fast("фото котов и кошек на фонах", Path("dataset/cats2"), limit=30, max_workers=8)
# --- конец ---
elapsed = time.perf_counter() - start  # секунды

# Переводим в часы, минуты, секунды
hours = int(elapsed // 3600)
minutes = int((elapsed % 3600) // 60)
seconds = elapsed % 60

print(f"Время: {hours} ч {minutes} мин {seconds:.2f} сек")