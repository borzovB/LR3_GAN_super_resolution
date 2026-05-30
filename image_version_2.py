# image_version_3.py
from ddgs import DDGS
from pathlib import Path
import requests
from PIL import Image
from io import BytesIO
import time
import random
import time

def download_images_ddg(query: str, save_dir: Path, limit: int = 30):
    save_dir.mkdir(parents=True, exist_ok=True)

    print(f"🔍 Поиск: '{query}'")
    print(f"📁 Сохранение в: {save_dir}\n")

    try:
        with DDGS() as ddgs:
            results = list(ddgs.images(
                query=query,  # ИСПРАВЛЕНО: было keywords=query
                max_results=limit,
                region="ru-ru",
                safesearch="moderate"
            ))

        print(f"✓ Найдено: {len(results)} изображений\n")

        for i, result in enumerate(results):
            try:
                img_url = result.get("image")
                if not img_url or not img_url.startswith("http"):
                    continue

                # Задержка для избежания rate limit
                time.sleep(random.uniform(1.0, 2.5))

                headers = {
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                }
                response = requests.get(img_url, timeout=15, headers=headers)
                response.raise_for_status()

                # Проверка изображения
                img = Image.open(BytesIO(response.content))
                img.verify()

                # Определение формата
                ext = img.format.lower() if img.format else "jpg"
                file_path = save_dir / f"{i:04d}.{ext}"

                # Сохранение
                img = Image.open(BytesIO(response.content))
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                img.save(file_path, quality=95)

                print(f"✓ [{i + 1:02d}/{len(results)}] {file_path.name} ({img.size[0]}x{img.size[1]})")

            except Exception as e:
                print(f"✗ [{i + 1:02d}] Ошибка: {str(e)[:60]}")
                continue

        print(f"\n✅ Готово! Скачано изображений: {sum(1 for _ in save_dir.glob('*.*'))}")

    except Exception as e:
        print(f"❌ Ошибка: {e}")

start = time.perf_counter()
# Использование
if __name__ == "__main__":
    download_images_ddg("фото котов и кошек на фонах", Path("dataset/cats1"), limit=30)
# --- конец ---
elapsed = time.perf_counter() - start  # секунды

# Переводим в часы, минуты, секунды
hours = int(elapsed // 3600)
minutes = int((elapsed % 3600) // 60)
seconds = elapsed % 60

print(f"Время: {hours} ч {minutes} мин {seconds:.2f} сек")